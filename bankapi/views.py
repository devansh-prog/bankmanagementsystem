from django.shortcuts import render,redirect
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from bankapi.models import User,Transaction
from .decorators import require_session_user_match
from bankapi.serializers import( UserLoginSerializer, CreditDebitSerializer,
                                TransactionSerializer, UserSerializer,UserCreateSerializer)
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
class RegisterUserView(APIView):
    @swagger_auto_schema(
        operation_description="Resgister a user",
        operation_summary="register",
        request_body=UserCreateSerializer,
        responses={
            201:openapi.Response(
                description="Registed successfully",
                schema=UserCreateSerializer
            ),
            400: openapi.Response(description="Invalid data"),
            },
    )
    def post(self, request):
        serializer = UserCreateSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({
                "message": "User created successfully",
                "user": {
                    "id": user.id,
                    "name": user.name,
                    "card_number": user.card_number,
                    "balance": user.balance
                }
            }, status=201)
        return Response(serializer.errors, status=400)
    
class LoginView(APIView):
    @swagger_auto_schema(
        operation_description="Login",
        operation_summary="Login",
        request_body=UserLoginSerializer,
        responses={
            200:openapi.Response(
                description="Loged in successfully",
                schema=UserLoginSerializer
            ),
            400: openapi.Response(description="Invalid data"),
            },
    )
    def post(self, request):
        serializer=UserLoginSerializer(data=request.data)
        if serializer.is_valid():
            try:
                user=User.objects.get(
                    card_number=serializer.validated_data['card_number'],
                    pin=serializer.validated_data['pin']
                )
                request.session['logged_in_user_id'] = user.id
                
                return Response({
                    "message": "Login successful",
                    "user_id": user.id,
                    "name": user.name,
                    "balance": user.balance
                })
            except User.DoesNotExist:
                return Response({'message':'Invalid card number or pin'},status=status.HTTP_400_BAD_REQUEST)
        return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)

class CreditView(APIView):
    @swagger_auto_schema(
        request_body=CreditDebitSerializer,
        responses={
            200:openapi.Response(description="sucessfull"),
            404:openapi.Response(description="Not found "),
            400:openapi.Response(description="bad req")
        }
    )
    @require_session_user_match 
    def post(self, request,user_id):
        serializer=CreditDebitSerializer(data=request.data)
        if serializer.is_valid():
            try:
                user=User.objects.get(id=user_id)
                user.balance+=serializer.validated_data['amount']
                user.save()
                Transaction.objects.create(
                    user=user,
                    amount=serializer.validated_data['amount'],
                    transaction_type="credit"
                )
                return Response({"message":"Amount credited","new_balance":user.balance}, status=status.HTTP_200_OK)
            except User.DoesNotExist:
                return Response({'message':'User not found'},status=status.HTTP_404_NOT_FOUND)
        return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)

class DebitView(APIView):
    @swagger_auto_schema(
        request_body=CreditDebitSerializer,
        responses={
            200:openapi.Response(description="sucessfull"),
            404:openapi.Response(description="Not found "),
            400:openapi.Response(description="bad req")
        }
    )
    @require_session_user_match
    def post(self, request, user_id):
        serializer = CreditDebitSerializer(data=request.data)
        if serializer.is_valid():
            try:
                user = User.objects.get(id=user_id)
                amount = serializer.validated_data['amount']
                if user.balance >= amount:
                    user.balance -= amount
                    user.save()
                    Transaction.objects.create(
                        user=user,
                        amount=amount,
                        transaction_type='debit'
                    )
                    return Response({"message": "Amount debited", "balance": user.balance}, status=status.HTTP_200_OK)
                else:
                    return Response({"error": "Insufficient funds"}, status=status.HTTP_400_BAD_REQUEST)
            except User.DoesNotExist:
                return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class StatementView(APIView):
    @require_session_user_match
    def get(self, request, user_id):
        try:
            user = User.objects.get(id=user_id)
            transactions_type=request.query_params.get('type')
            transactions = user.transactions.all().order_by('-timestamp')
            if transactions_type:
                transactions = transactions.filter(transaction_type=transactions_type)
            if not transactions.exists():
                return Response({"user":UserSerializer(user).data,
                                 "message":f"no records for '{transactions_type} transaction' found"}, status=status.HTTP_404_NOT_FOUND)
            serializer = TransactionSerializer(transactions, many=True)
            return Response({
                "user": UserSerializer(user).data,
                "transactions": serializer.data
            }, status=status.HTTP_200_OK)
        except User.DoesNotExist:
            return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)
#frountend   
def userLogin(request):
    if request.method == "POST":
        serializer = UserLoginSerializer(data=request.POST)
        if serializer.is_valid():
            card_number = serializer.validated_data["card_number"]
            pin = serializer.validated_data["pin"]
            try:
                user = User.objects.get(card_number=card_number, pin=pin)
                request.session["logged_in_user_id"] = user.id
                return render(request, "sucess.html", {"user": user})
            except User.DoesNotExist:
                errors = {"non_field_errors": ["Invalid card number or PIN"]}
                return render(request, "base.html", {"errors": errors})
        else:
            return render(request, "base.html", {"errors": serializer.errors})


    return render(request, "base.html")