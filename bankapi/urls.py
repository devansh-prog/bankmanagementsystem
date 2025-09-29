from django.urls import path
from bankapi.views import LoginView, CreditView, DebitView, StatementView,RegisterUserView,userLogin
app_name = "bankapi"
urlpatterns = [
    path('register/',RegisterUserView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('credit/<int:user_id>/', CreditView.as_view(), name='credit'),
    path('debit/<int:user_id>/', DebitView.as_view(), name='debit'),
    path('statement/<int:user_id>/', StatementView.as_view(), name='statement'),
    #frountend urls 
    path('userlogin/',userLogin,name='user-login'),
    
]
