from django.db import models

class User(models.Model):
    name= models.CharField(max_length=100)
    card_number=models.CharField(max_length=16,unique=True)
    pin=models.CharField(max_length=4)
    balance=models.DecimalField(max_digits=12,decimal_places=2,default=0.0)
    def __str__(self):
        return self.name
    
class Transaction(models.Model):
    user= models.ForeignKey(User,on_delete=models.CASCADE,related_name="transactions")
    amount=models.DecimalField(max_digits=10,decimal_places=2)
    TRANSACTION_TYPE=(
        ('credit','Credit'),
        ('debit','Debit'),
    )
    transaction_type=models.CharField(max_length=10,choices=TRANSACTION_TYPE)
    timestamp=models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.transaction_type} of {self.amount} for {self.user.name}"
    