import numpy as np
import pickle
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import TensorDataset, DataLoader
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score, accuracy_score, classification_report
import matplotlib.pyplot as plt
import os

# Set device
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
print(f"Using device: {device}")

print("Starting LSTM Training (PyTorch)...")

# 1. Load Data
data_dir = 'data/lstm_processed'
try:
    X = np.load(os.path.join(data_dir, 'X_lstm.npy'))
    y = np.load(os.path.join(data_dir, 'y_lstm.npy'))
    with open(os.path.join(data_dir, 'lstm_features.json'), 'rb') as f:
        features = pickle.load(f)
    print(f"Data Loaded: X={X.shape}, y={y.shape}")
except FileNotFoundError:
    print("Error: Processed data not found. Run prepare_lstm_data.py first.")
    exit(1)

# 2. Split Data (Stratified)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# Convert to PyTorch Tensors
X_train_tensor = torch.FloatTensor(X_train).to(device)
y_train_tensor = torch.FloatTensor(y_train).to(device)
X_test_tensor = torch.FloatTensor(X_test).to(device)
y_test_tensor = torch.FloatTensor(y_test).to(device)

# Create DataLoaders
train_dataset = TensorDataset(X_train_tensor, y_train_tensor)
test_dataset = TensorDataset(X_test_tensor, y_test_tensor)

batch_size = 32
train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
test_loader = DataLoader(test_dataset, batch_size=batch_size, shuffle=False)

# 3. Calculate Class Weights
neg, pos = np.bincount(y_train.astype(int))
pos_weight = torch.tensor([neg / pos], dtype=torch.float32).to(device)
print(f"Pos Weight for Loss: {pos_weight.item():.2f}")

# 4. Define Model
class LSTMModel(nn.Module):
    def __init__(self, input_dim, hidden_dim, layer_dim, output_dim, dropout_prob):
        super(LSTMModel, self).__init__()
        
        self.hidden_dim = hidden_dim
        self.layer_dim = layer_dim
        
        self.lstm = nn.LSTM(
            input_dim, hidden_dim, layer_dim, 
            batch_first=True, dropout=dropout_prob if layer_dim > 1 else 0
        )
        
        self.fc = nn.Linear(hidden_dim, output_dim)
        self.dropout = nn.Dropout(dropout_prob)
        self.sigmoid = nn.Sigmoid()
    
    def forward(self, x):
        # Initialize hidden state with zeros
        h0 = torch.zeros(self.layer_dim, x.size(0), self.hidden_dim).to(device)
        c0 = torch.zeros(self.layer_dim, x.size(0), self.hidden_dim).to(device)
        
        # Forward propagate LSTM
        out, (hn, cn) = self.lstm(x, (h0, c0))
        
        # Index hidden state of last time step
        out = self.dropout(out[:, -1, :])
        out = self.fc(out)
        out = self.sigmoid(out)
        return out

input_dim = X.shape[2]
hidden_dim = 64
layer_dim = 2
output_dim = 1
dropout_prob = 0.3

model = LSTMModel(input_dim, hidden_dim, layer_dim, output_dim, dropout_prob).to(device)
print(model)

# 5. Training Loop
criterion = nn.BCEWithLogitsLoss(pos_weight=pos_weight) # Using BCEWithLogits for stability but combining sigmoid manually creates issue. 
# Better: BCELoss since model has Sigmoid.
criterion = nn.BCELoss() # Using weighted manual implementation or simpler approach
# Let's use weighted BCELoss manually
def weighted_binary_cross_entropy(output, target, weights=None):
    if weights is not None:
        assert len(weights) == 2
        loss = weights[1] * (target * torch.log(output + 1e-7)) + \
               weights[0] * ((1 - target) * torch.log(1 - output + 1e-7))
    else:
        loss = target * torch.log(output + 1e-7) + (1 - target) * torch.log(1 - output + 1e-7)
    return torch.neg(torch.mean(loss))

optimizer = optim.Adam(model.parameters(), lr=0.001)

num_epochs = 50
train_losses = []
val_scores = []
best_auc = 0
best_model_state = None
patience = 10
patience_counter = 0

print("\nTraining...")
for epoch in range(num_epochs):
    model.train()
    running_loss = 0.0
    
    for i, (inputs, labels) in enumerate(train_loader):
        optimizer.zero_grad()
        outputs = model(inputs).squeeze()
        
        # Manual weighted loss
        # Weight for class 1 is pos_weight, class 0 is 1.0
        # But simpler to just use standard PyTorch weighting
        loss = -(pos_weight * labels * torch.log(outputs + 1e-7) + 
                 (1 - labels) * torch.log(1 - outputs + 1e-7)).mean()
        
        loss.backward()
        optimizer.step()
        running_loss += loss.item()
    
    avg_train_loss = running_loss / len(train_loader)
    train_losses.append(avg_train_loss)
    
    # Validation
    model.eval()
    val_preds = []
    val_targets = []
    with torch.no_grad():
        for inputs, labels in test_loader:
            outputs = model(inputs).squeeze()
            val_preds.extend(outputs.cpu().numpy())
            val_targets.extend(labels.cpu().numpy())
    
    val_auc = roc_auc_score(val_targets, val_preds)
    val_scores.append(val_auc)
    
    print(f"Epoch {epoch+1}/{num_epochs} | Loss: {avg_train_loss:.4f} | Val AUC: {val_auc:.4f}")
    
    # Early Stopping
    if val_auc > best_auc:
        best_auc = val_auc
        best_model_state = model.state_dict()
        patience_counter = 0
    else:
        patience_counter += 1
        if patience_counter >= patience:
            print("Early stopping triggered.")
            break

# 6. Final Evaluation
model.load_state_dict(best_model_state)
model.eval()
all_preds = []
all_targets = []

with torch.no_grad():
    for inputs, labels in test_loader:
        outputs = model(inputs).squeeze()
        all_preds.extend(outputs.cpu().numpy())
        all_targets.extend(labels.cpu().numpy())

y_pred = (np.array(all_preds) > 0.5).astype(int)
auc = roc_auc_score(all_targets, all_preds)
acc = accuracy_score(all_targets, y_pred)

print(f"\nLSTM Results (PyTorch):")
print(f"  AUC: {auc:.4f}")
print(f"  Accuracy: {acc:.4f}")
print("\nClassification Report:")
print(classification_report(all_targets, y_pred))

# 7. Save Model
output_dir = 'models/trained_models'
os.makedirs(output_dir, exist_ok=True)
torch.save(model.state_dict(), os.path.join(output_dir, 'lstm_24hour.pth'))
print(f"Model saved to {output_dir}/lstm_24hour.pth")

# 8. Plot History
plt.figure(figsize=(12, 4))
plt.subplot(1, 2, 1)
plt.plot(train_losses, label='Train Loss')
plt.title('Training Loss')
plt.legend()

plt.subplot(1, 2, 2)
plt.plot(val_scores, label='Val AUC')
plt.title('Validation AUC')
plt.legend()

plt.tight_layout()
plt.savefig('lstm_training_history.png')
print("Model history plot saved.")
