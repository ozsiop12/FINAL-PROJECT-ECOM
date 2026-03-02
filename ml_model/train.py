import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score, KFold
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.preprocessing import StandardScaler
import joblib
import os
from ucimlrepo import fetch_ucirepo

# Load data
print("Loading dataset...")
online_retail = fetch_ucirepo(id=352)
X = online_retail.data.features
y = online_retail.data.targets
df = pd.concat([X, y], axis=1)
print(f"Loaded {df.shape[0]} rows, {df.shape[1]} columns")

# Clean data
df = df.dropna(subset=['CustomerID', 'Quantity', 'UnitPrice'])
df = df[df['Quantity'] > 0]
df = df[df['UnitPrice'] > 0]
df['TotalSpent'] = df['Quantity'] * df['UnitPrice']
df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'], errors='coerce')
df = df.dropna(subset=['InvoiceDate'])

# Create features
df['TransactionID'] = df.groupby(['CustomerID', 'InvoiceDate']).ngroup()

customer_df = df.groupby('CustomerID').agg({
    'TransactionID': 'nunique',
    'Quantity': 'sum',
    'TotalSpent': ['sum', 'mean', 'std'],
    'InvoiceDate': lambda x: (x.max() - x.min()).days
})

customer_df.columns = ['transaction_count', 'total_items', 'total_spent', 
                       'avg_transaction_value', 'std_transaction_value', 
                       'customer_lifetime_days']

customer_df['std_transaction_value'] = customer_df['std_transaction_value'].fillna(0)
customer_df['avg_items_per_transaction'] = customer_df['total_items'] / customer_df['transaction_count']

# Remove outliers and invalid data
customer_df = customer_df[customer_df['total_spent'] <= customer_df['total_spent'].quantile(0.99)]
customer_df = customer_df[customer_df['customer_lifetime_days'] > 0]

print(f"Processed {len(customer_df)} customers")

# Prepare X and y
feature_cols = ['transaction_count', 'total_items', 'avg_transaction_value', 
                'std_transaction_value', 'customer_lifetime_days', 'avg_items_per_transaction']

X = customer_df[feature_cols]
y = customer_df['total_spent']

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
print(f"Training: {len(X_train)}, Test: {len(X_test)}")

# Scale features
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# Train model
model = LinearRegression()
model.fit(X_train_scaled, y_train)

# Evaluate
y_pred_train = model.predict(X_train_scaled)
y_pred_test = model.predict(X_test_scaled)

train_r2 = r2_score(y_train, y_pred_train)
test_r2 = r2_score(y_test, y_pred_test)
test_mae = mean_absolute_error(y_test, y_pred_test)
test_rmse = np.sqrt(mean_squared_error(y_test, y_pred_test))

print(f"\nTraining R²: {train_r2:.4f}")
print(f"Test R²: {test_r2:.4f}")
print(f"MAE: ${test_mae:.2f}")
print(f"RMSE: ${test_rmse:.2f}")

# Cross-validation
kf = KFold(n_splits=5, shuffle=True, random_state=42)
cv_r2 = cross_val_score(model, X_train_scaled, y_train, cv=kf, scoring='r2')
cv_mae = cross_val_score(model, X_train_scaled, y_train, cv=kf, scoring='neg_mean_absolute_error')

print(f"\nCross-Validation R²: {cv_r2.mean():.4f}")
print(f"Cross-Validation MAE: ${-cv_mae.mean():.2f}")

# Save model
os.makedirs('ml_model/saved_models', exist_ok=True)
os.makedirs('ml_model/data', exist_ok=True)

model_data = {
    'model': model,
    'scaler': scaler,
    'feature_names': feature_cols,
    'metrics': {
        'train_r2': float(train_r2),
        'test_r2': float(test_r2),
        'test_mae': float(test_mae),
        'test_rmse': float(test_rmse)
    }
}

joblib.dump(model_data, 'ml_model/saved_models/spending_predictor.pkl')
customer_df.to_csv('ml_model/data/customer_features.csv')

print("\nModel saved to ml_model/saved_models/spending_predictor.pkl")


