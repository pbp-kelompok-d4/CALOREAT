from django.contrib.auth import authenticate
from drf_spectacular.utils import OpenApiResponse, extend_schema, inline_serializer
from rest_framework import serializers
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .forms import RegisterForm


@extend_schema(
    tags=["Auth"],
    summary="Register a new account",
    request=inline_serializer(
        name="RegisterRequest",
        fields={
            "full_name": serializers.CharField(),
            "email": serializers.EmailField(),
            "password": serializers.CharField(),
        },
    ),
    responses={
        201: inline_serializer(
            name="RegisterResponse",
            fields={"detail": serializers.CharField()},
        ),
        400: OpenApiResponse(description="Validation error."),
    },
)
@api_view(["POST"])
@permission_classes([AllowAny])
def api_register(request):
    form = RegisterForm(request.data)
    if not form.is_valid():
        return Response({"errors": form.errors.get_json_data()}, status=400)
    form.save()
    return Response({"detail": "Akun berhasil dibuat. Silakan login."}, status=201)


@extend_schema(
    tags=["Auth"],
    summary="Login and obtain auth token",
    request=inline_serializer(
        name="LoginRequest",
        fields={
            "email": serializers.EmailField(),
            "password": serializers.CharField(),
        },
    ),
    responses={
        200: inline_serializer(
            name="LoginResponse",
            fields={
                "token": serializers.CharField(),
                "name": serializers.CharField(),
                "email": serializers.EmailField(),
            },
        ),
        400: OpenApiResponse(description="Invalid email or password."),
    },
)
@api_view(["POST"])
@permission_classes([AllowAny])
def api_login(request):
    user = authenticate(
        username=request.data.get("email"),
        password=request.data.get("password"),
    )
    if user is None:
        return Response({"detail": "Email atau password salah."}, status=400)
    token, _ = Token.objects.get_or_create(user=user)
    return Response({
        "token": token.key,
        "name": user.get_full_name(),
        "email": user.email,
    })


@extend_schema(
    tags=["Auth"],
    summary="Logout and revoke current auth token",
    request=None,
    responses={
        204: OpenApiResponse(description="Logged out."),
        401: OpenApiResponse(description="Authentication credentials were not provided."),
    },
)
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def api_logout(request):
    if request.auth is not None:
        request.auth.delete()
    else:
        Token.objects.filter(user=request.user).delete()
    return Response(status=204)


@extend_schema(
    tags=["Auth"],
    summary="Get currently authenticated user",
    responses={
        200: inline_serializer(
            name="CurrentUserResponse",
            fields={
                "name": serializers.CharField(),
                "email": serializers.EmailField(),
            },
        ),
        401: OpenApiResponse(description="Authentication credentials were not provided."),
    },
)
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def api_me(request):
    return Response({
        "name": request.user.get_full_name(),
        "email": request.user.email,
    })