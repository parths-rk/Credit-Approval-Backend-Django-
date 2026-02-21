from django.db import models

# Create your models here.

# Customer table 

class Customer(models.Model):
    customer_id=models.IntegerField(unique=True)
    first_name=models.CharField(max_length=100)
    last_name=models.CharField(max_length=100)
    age=models.IntegerField(null=True, blank=True)
    phone_number=models.CharField(max_length=15)

    monthly_salary = models.FloatField()
    approved_limit = models.FloatField()
    current_debt = models.FloatField(default=0)

    #String output in console

    def __str__(self):
        return f"{self.first_name} {self.last_name}"
    
    # Loan DB Module Table



class Loan(models.Model):
    loan_id = models.IntegerField(unique=True)

    # Many one relation

    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name="loans"
    )

    loan_amount = models.FloatField()
    tenure = models.IntegerField()
    interest_rate = models.FloatField()

    monthly_repayment = models.FloatField()
    emis_paid_on_time = models.IntegerField()

    start_date = models.DateField()
    end_date = models.DateField()

    def __str__(self):
        return f"Loan {self.loan_id} - {self.customer}"
       