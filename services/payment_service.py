import razorpay
import os
from datetime import datetime
from sqlalchemy.orm import Session

class PaymentService:
    """Integration with Razorpay for payments"""
    
    def __init__(self):
        self.client = razorpay.Client(
            auth=(
                os.getenv("RAZORPAY_KEY_ID", ""),
                os.getenv("RAZORPAY_KEY_SECRET", "")
            )
        )
    
    def create_payment_order(self, transaction_id: int, amount: float, description: str):
        """
        Create a payment order in Razorpay
        Returns order ID for frontend payment processing
        """
        try:
            order_data = {
                "amount": int(amount * 100),  # Razorpay uses paise
                "currency": "INR",
                "receipt": f"transaction_{transaction_id}",
                "description": description
            }
            
            order = self.client.order.create(data=order_data)
            return {
                "order_id": order['id'],
                "amount": amount,
                "currency": "INR",
                "status": "created"
            }
        except Exception as e:
            return {"error": str(e)}
    
    def verify_payment(self, payment_id: str, order_id: str, signature: str):
        """
        Verify payment signature after successful payment
        """
        try:
            body = order_id + "|" + payment_id
            expected_signature = self.generate_signature(body, os.getenv("RAZORPAY_KEY_SECRET", ""))
            
            if expected_signature == signature:
                return True
            return False
        except Exception as e:
            print(f"Payment verification failed: {e}")
            return False
    
    def generate_signature(self, body: str, secret: str):
        """Generate HMAC SHA256 signature"""
        import hmac
        import hashlib
        
        generated_signature = hmac.new(
            secret.encode(),
            body.encode(),
            hashlib.sha256
        ).hexdigest()
        return generated_signature
    
    def create_transfer(self, account_id: str, amount: float, description: str):
        """
        Create transfer to worker account
        Requires linked bank account
        """
        try:
            transfer_data = {
                "account": account_id,
                "amount": int(amount * 100),
                "currency": "INR",
                "description": description
            }
            
            transfer = self.client.transfer.create(data=transfer_data)
            return {
                "transfer_id": transfer['id'],
                "status": transfer['status']
            }
        except Exception as e:
            return {"error": str(e)}

# Global payment service
payment_service = PaymentService()

# Payment API Endpoints (add to main.py)

from fastapi import HTTPException

class PaymentRequest(BaseModel):
    transaction_id: int
    amount: float
    description: str

@app.post("/api/payments/create-order")
def create_payment_order(request: PaymentRequest):
    """Create payment order"""
    result = payment_service.create_payment_order(
        request.transaction_id,
        request.amount,
        request.description
    )
    return result

class PaymentVerification(BaseModel):
    payment_id: str
    order_id: str
    signature: str
    transaction_id: int

@app.post("/api/payments/verify")
def verify_payment(request: PaymentVerification, db: Session = Depends(get_db)):
    """Verify payment and update transaction"""
    from database.models import Transaction
    
    is_valid = payment_service.verify_payment(
        request.payment_id,
        request.order_id,
        request.signature
    )
    
    if not is_valid:
        raise HTTPException(status_code=400, detail="Payment verification failed")
    
    # Update transaction
    transaction = db.query(Transaction).filter(Transaction.id == request.transaction_id).first()
    if transaction:
        transaction.status = "completed"
        transaction.payment_method = "razorpay"
        transaction.transaction_hash = request.payment_id
        transaction.completed_at = datetime.utcnow()
        
        # Release escrow to worker
        payment_service.create_transfer(
            account_id=transaction.worker_id,
            amount=transaction.amount,
            description=f"Payment for issue #{transaction.issue_id}"
        )
        
        db.commit()
    
    return {"message": "Payment verified and processed"}