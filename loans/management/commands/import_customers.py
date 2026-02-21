import pandas as pd
from django.core.management.base import BaseCommand
from loans.models import Customer


# Command declaration
class Command(BaseCommand):
    help = "Import customer data from excel db"

    def handle(self,  *args, **kwargs): #withhin the class function
        file_path = "data/customer_data.xlsx"

        df = pd.read_excel(file_path)

        # normalize Excel column names
        df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

        #for loop

        for _, row in df.iterrows():
            #Create if not or update
            Customer.objects.update_or_create(
                 customer_id=row["customer_id"],
                defaults={
                    "first_name": row["first_name"],
                    "last_name": row["last_name"],
                    "phone_number": str(row["phone_number"]), #prevent floating
                    "monthly_salary": row["monthly_salary"],
                    "approved_limit": row["approved_limit"],
                    "current_debt": 0,
                },
            )

            #output

        self.stdout.write(self.style.SUCCESS("Customer data imported successfully"))

