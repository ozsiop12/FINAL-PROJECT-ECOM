from ml_model.model import SpendingPredictor
from repository.database import database
from sqlalchemy import select, func
from model.order import order_table
from model.order_item import order_item_table
from model.order_status import OrderStatus
import numpy as np


# Lazy load predictor to avoid crashing backend on startup if model not available
_predictor = None

def get_predictor():
    global _predictor
    if _predictor is None:
        try:
            _predictor = SpendingPredictor()
        except Exception as e:
            print(f"Warning: ML model not available: {e}")
            _predictor = False
    return _predictor if _predictor is not False else None


async def get_user_spending_features(user_id: int):
    """Extract features from database for a specific user"""
    
    # Get all purchased (CLOSE) orders for user
    query = select(order_table).where(
        order_table.c.user_id == user_id,
        order_table.c.status == OrderStatus.CLOSE.value
    )
    orders = await database.fetch_all(query)
    
    if not orders or len(orders) == 0:
        return None
    
    # Calculate features
    transaction_count = len(orders)
    prices = [float(order['total_price']) for order in orders]
    
    # Get total items across all orders
    total_items = 0
    for order in orders:
        items_query = select(func.sum(order_item_table.c.quantity)).where(
            order_item_table.c.order_id == order['order_id']
        )
        result = await database.fetch_val(items_query)
        total_items += int(result) if result else 0
    
    # Calculate customer lifetime in days
    order_dates = [order['order_date'] for order in orders]
    oldest_date = min(order_dates)
    newest_date = max(order_dates)
    customer_lifetime_days = (newest_date - oldest_date).days
    
    # Handle same-day customers
    if customer_lifetime_days == 0:
        customer_lifetime_days = 1
    
    features = {
        'transaction_count': transaction_count,
        'total_items': total_items,
        'avg_transaction_value': np.mean(prices),
        'std_transaction_value': np.std(prices) if len(prices) > 1 else 0,
        'customer_lifetime_days': customer_lifetime_days,
        'avg_items_per_transaction': total_items / transaction_count
    }
    
    return features


async def predict_user_spending(user_id: int):
    """Get spending prediction for a user"""
    
    predictor = get_predictor()
    if not predictor or not predictor.is_model_available():
        return {
            'error': 'Model not available',
            'message': 'ML model not trained. Run: python ml_model/train.py'
        }
    
    features = await get_user_spending_features(user_id)
    
    if features is None:
        return {
            'error': 'Insufficient data',
            'message': 'User has no purchased (CLOSE) orders yet'
        }
    
    prediction = predictor.predict(features)
    
    return {
        'user_id': user_id,
        'predicted_total_spending': round(prediction, 2),
        'current_features': features,
        'model_info': {
            'model_type': 'Linear Regression',
            'test_r2_score': predictor.metrics.get('test_r2', 0) if predictor.metrics else 0
        }
    }


async def get_model_info():
    """Get information about the trained model"""
    
    predictor = get_predictor()
    if not predictor or not predictor.is_model_available():
        return {
            'status': 'not_available',
            'message': 'Model not trained. Run: python ml_model/train.py'
        }
    
    return {
        'status': 'available',
        'model_type': 'Linear Regression',
        'features': predictor.feature_names,
        'metrics': predictor.metrics,
        'dataset': 'UCI Online Retail (541,909 transactions, 2,741 customers)',
        'target': 'Total customer spending prediction'
    }
