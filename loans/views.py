from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Customer, Loan
from .serializers import CustomerSerializer, LoanSerializer
from math import pow
from django.db.models import Sum
from datetime import date
from django.shortcuts import get_object_or_404



def calculate_emi(P, R, N):
    R = R / (12 * 100)
    emi = P * R * pow(1 + R, N) / (pow(1 + R, N) - 1)
    return round(emi, 2)

def calculate_credit_score(customer):

    loans = Loan.objects.filter(customer=customer)

    if customer.current_debt > customer.approved_limit:
        return 0

    score = 50

    total_loans = loans.count()

    if total_loans > 0:
        score -= 20

    paid_on_time = loans.filter(end_date__lt=date.today()).count()
    score += min(paid_on_time * 5, 20)

    current_year_loans = loans.filter(start_date__year=date.today().year).count()
    score += min(current_year_loans * 5, 20)

    total_volume = loans.aggregate(Sum("loan_amount"))["loan_amount__sum"] or 0

    if total_volume > customer.approved_limit:
        score += 20

    return min(score, 100)


@api_view(['POST'])
def register(request):
    data = request.data

    approved_limit = round(36 * data['monthly_salary'], -5)

    latest_customer = Customer.objects.order_by('-customer_id').first()
    new_customer_id = 1 if not latest_customer else latest_customer.customer_id + 1

    customer = Customer.objects.create(
        customer_id=new_customer_id,
        first_name=data['first_name'],
        last_name=data['last_name'],
        age=data['age'],
        phone_number=data['phone_number'],
        monthly_salary=data['monthly_salary'],
        approved_limit=approved_limit,
        current_debt=0
    )

    return Response(CustomerSerializer(customer).data)


@api_view(['POST'])
def check_eligibility(request):

    customer = Customer.objects.get(id=request.data['customer_id'])

    #  real credit score
    credit_score = calculate_credit_score(customer)

    interest_rate = request.data['interest_rate']
    corrected_interest_rate = interest_rate

    #  interest slab logic
    if credit_score > 50:
        approval = True

    elif 30 < credit_score <= 50:
        if interest_rate < 12:
            approval = False
            corrected_interest_rate = 12
        else:
            approval = True

    elif 10 < credit_score <= 30:
        if interest_rate < 16:
            approval = False
            corrected_interest_rate = 16
        else:
            approval = True

    else:
        approval = False

    #  EMI vs salary rule
    total_emi = Loan.objects.filter(customer=customer).aggregate(
        Sum("monthly_repayment")
    )["monthly_repayment__sum"] or 0

    if total_emi > 0.5 * customer.monthly_salary:
        approval = False

    #  calculate EMI
    emi = calculate_emi(
        request.data['loan_amount'],
        interest_rate,
        request.data['tenure']
    )

    return Response({
        "customer_id": customer.id,
        "approval": approval,
        "interest_rate": interest_rate,
        "corrected_interest_rate": corrected_interest_rate,
        "tenure": request.data['tenure'],
        "monthly_installment": emi,
        "credit_score": credit_score
    })

@api_view(['POST'])
def create_loan(request):

    customer = Customer.objects.get(id=request.data['customer_id'])

    # get credit score
    credit_score = calculate_credit_score(customer)

    interest_rate = request.data['interest_rate']
    corrected_interest_rate = interest_rate

    # slab logic
    if credit_score > 50:
        approval = True

    elif 30 < credit_score <= 50:
        if interest_rate < 12:
            approval = False
            corrected_interest_rate = 12
        else:
            approval = True

    elif 10 < credit_score <= 30:
        if interest_rate < 16:
            approval = False
            corrected_interest_rate = 16
        else:
            approval = True

    else:
        approval = False

    # EMI vs salary rule
    total_emi = Loan.objects.filter(customer=customer).aggregate(
        Sum("monthly_repayment")
    )["monthly_repayment__sum"] or 0

    emi = calculate_emi(
        request.data['loan_amount'],
        corrected_interest_rate,
        request.data['tenure']
    )

    if total_emi + emi > 0.5 * customer.monthly_salary:
        approval = False

    # if not approved
    if not approval:
        return Response({
            "loan_id": None,
            "customer_id": customer.id,
            "loan_approved": False,
            "message": "Loan not approved based on eligibility",
            "monthly_installment": emi
        })

    #  GENERATE CUSTOM loan_id
    latest_loan = Loan.objects.order_by('-loan_id').first()
    new_loan_id = 1 if not latest_loan else latest_loan.loan_id + 1

    #  CREATE LOAN
    loan = Loan.objects.create(
        loan_id=new_loan_id,
        customer=customer,
        loan_amount=request.data['loan_amount'],
        interest_rate=corrected_interest_rate,
        tenure=request.data['tenure'],
        monthly_repayment=emi,
        emis_paid_on_time=0,
        start_date=date.today(),
        end_date=date.today()
    )

    return Response({
        "loan_id": loan.loan_id,
        "customer_id": customer.id,
        "loan_approved": True,
        "message": "Loan approved",
        "monthly_installment": emi
    })

@api_view(['GET'])
def view_loan(request, loan_id):
    loan = get_object_or_404(Loan, loan_id=loan_id)
    return Response(LoanSerializer(loan).data)


@api_view(['GET'])
def view_loans(request, customer_id):
    customer = get_object_or_404(Customer, customer_id=customer_id)
    loans = Loan.objects.filter(customer=customer)
    return Response(LoanSerializer(loans, many=True).data)