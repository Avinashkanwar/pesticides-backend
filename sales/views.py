from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from products.models import Product
from .models import Sale, Customer, Debtor
from django.utils import timezone
from django.db.models import Sum
from .serializers import SaleSerializer

class DashboardAPIView(APIView):
    def get(self, request):
        dealer = getattr(request.user, 'dealer', None)
        if not dealer:
            # Fallback for testing if no dealer is associated
            from dealers.models import Dealer
            dealer = Dealer.objects.first()

        if not dealer:
            return Response({"error": "No dealer found."}, status=status.HTTP_404_NOT_FOUND)

        total_products = Product.objects.filter(dealer=dealer).count()
        total_customers = Customer.objects.filter(dealer=dealer).count()
        
        total_sales_agg = Sale.objects.filter(dealer=dealer).aggregate(total=Sum('total_amount'))
        total_sales = total_sales_agg['total'] or 0
        
        month = timezone.now().month
        monthly_earnings_agg = Sale.objects.filter(
            dealer=dealer,
            created_at__month=month
        ).aggregate(total=Sum('paid_amount'))
        monthly_earnings = monthly_earnings_agg['total'] or 0

        year = timezone.now().year
        yearly_earnings_agg = Sale.objects.filter(
            dealer=dealer,
            created_at__year=year
        ).aggregate(total=Sum('paid_amount'))
        yearly_earnings = yearly_earnings_agg['total'] or 0

        total_credit_agg = Debtor.objects.filter(dealer=dealer).aggregate(total=Sum('due_amount'))
        total_credit_balance = total_credit_agg['total'] or 0

        recent_sales_qs = Sale.objects.filter(dealer=dealer).order_by('-created_at')[:10]
        recent_sales = SaleSerializer(recent_sales_qs, many=True).data
        
        return Response({
            "total_products": total_products,
            "total_customers": total_customers,
            "total_sales": total_sales,
            "monthly_earnings": monthly_earnings,
            "yearly_earnings": yearly_earnings,
            "total_credit_balance": total_credit_balance,
            "recent_sales": recent_sales
        }, status=status.HTTP_200_OK)

class DebtorListAPIView(APIView):
    def get(self, request):
        dealer = getattr(request.user, 'dealer', None)
        if not dealer:
            from dealers.models import Dealer
            dealer = Dealer.objects.first()

        if not dealer:
            return Response({"error": "No dealer found."}, status=status.HTTP_404_NOT_FOUND)

        # Retrieve all debtors with an active due amount (or all records depending on preference, here we filter for outstanding debts usually > 0)
        from .serializers import DebtorSerializer
        debtors = Debtor.objects.filter(dealer=dealer, due_amount__gt=0).order_by('-due_amount')
        serializer = DebtorSerializer(debtors, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
