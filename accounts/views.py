from django.shortcuts import render
from django.contrib.auth.models import User
from django.contrib.auth import login, logout, authenticate
from django.middleware.csrf import get_token

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

@api_view(["POST"])
@permission_classes([AllowAny])
def signup_view(request):
    data = request.data
    
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    
    if not username or not password:
        return Response(
            { "error": "Username and password Required" },
            status= status.HTTP_400_BAD_REQUEST
        )
        
    if User.objects.filter(username = username).exists():
        return Response(
            { "error": "User Already Exists"},
            status=status.HTTP_400_BAD_REQUEST
        )
        
    user = User.objects.create_user(
        username=username,
        email=email,
        password=password
    )
    
    login(request, user)
    
    return Response(
        { "message": "User created and logged in" },
        status=status.HTTP_201_CREATED
    )
    
    
@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    username = request.data.get("username")
    password = request.data.get("password")
    
    user = authenticate(
        request,
        username = username,
        password = password
    )
    
    if user is None:
        return Response(
            { "Message": "Invalid credentials"},
            status=status.HTTP_401_UNAUTHORIZED
        )
        
    login(request, user)
    
    return Response(
        { "message": "Logged in" },
        status=status.HTTP_200_OK
    )
    
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def logout_view(request):
    logout(request)

    return Response(
        { "message": "Logged out Successfully"},
        status=status.HTTP_200_OK
    )
  
@api_view(['GET'])
@permission_classes([IsAuthenticated])  
def me_view(request):
    user = request.user
    
    return Response({
        "id": user.id,
        "username": user.username,
        "email": user.email,
    })
    
@api_view(['GET'])
@permission_classes([AllowAny])
def csrf_view(request):
    return Response(
        { "csrfToken": get_token(request)}
    )