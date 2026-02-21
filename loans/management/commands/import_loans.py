import pandas as pd
from django.core.management.base import BaseCommand
from loans.models import Loan, Customer

#Base command

class Command(BaseCommand):
    help = "Import loans from Excel"

    #function self

    def handle(self, *args, **kwargs):
        file_path="data/loan_data.xlsx"

        #pandas
        df=pd.read_excel(file_path)
        df.columns = df.columns.str.strip().str.lower.str.replace(" ", "_")

        for _, row in df.iterrows():
            customer = Customer.objects.get(customer_id=row["customer_id"])

            Loan.objects.update_or_create(
                loan_id=row["loan_id"],
                defaults={
                    "customer": customer,
                    "loan_amount": row["loan_amount"],
                    "tenure": row["tenure"],
                    "interest_rate": row["interest_rate"],
                    "monthly_repayment": row["monthly_repayment"],
                    "emis_paid_on_time": row["emis_paid_on_time"],
                    "start_date": row["start_date"],
                    "end_date": row["end_date"]
                    },

            )

        import pandas as pd
from django.core.management.base import BaseCommand
from loans.models import Loan, Customer


class Command(BaseCommand):
    help = "Import loans from Excel"

    def handle(self, *args, **kwargs):
        file_path = "data/loan_data.xlsx"

        df = pd.read_excel(file_path)
        df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

        for _, row in df.iterrows():
            customer = Customer.objects.get(customer_id=row["customer_id"])

            Loan.objects.update_or_create(
                loan_id=row["loan_id"],
                defaults={
                    "customer": customer,
                    "loan_amount": row["loan_amount"],
                    "tenure": row["tenure"],
                    "interest_rate": row["interest_rate"],
                    "monthly_repayment": row["monthly_payment"],
                    "emis_paid_on_time": row["emis_paid_on_time"],
                    "start_date": row["date_of_approval"],
                    "end_date": row["end_date"],
                },
            )

        self.stdout.write(self.style.SUCCESS("Loan data imported successfully"))