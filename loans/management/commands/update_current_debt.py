from django.core.management.base import BaseCommand
from django.utils.timezone import now
from django.db.models import Sum
from loans.models import Customer


class Command(BaseCommand):
    help = "Update current debt for all customers based on active loans"

    def handle(self, *args, **kwargs):
        today = now().date()

        for customer in Customer.objects.all():

            # Get only ACTIVE loans
            active_loans = customer.loans.filter(
                start_date__lte=today,
                end_date__gte=today
            )

            # Sum their loan amounts
            total_debt = active_loans.aggregate(
                total=Sum("loan_amount")
            )["total"] or 0

            # Update customer
            customer.current_debt = total_debt
            customer.save()

        self.stdout.write(self.style.SUCCESS("Current debt updated successfully"))  