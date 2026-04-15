from rest_framework.decorators import api_view,permission_classes
from rest_framework.response import Response
from .services import (
    get_dashboard_kpis,
    get_revenue_over_time,
    get_sales_by_category,
    get_revenue_by_region,
    get_payment_distribution,
    get_monthly_growth,
    get_ranked_categories,
    get_top_products,
    get_ranked_regions,
    get_orders,
    get_monthly_revenue_growth,
    get_category_performance,
    get_regional_quarter_performance,
    get_recent_daily_units
)
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from rest_framework import status
from django.contrib.auth.models import User
from rest_framework.permissions import AllowAny
# Create your views here.

@api_view(['POST'])
@permission_classes([AllowAny])
def register_view(request):

    username = request.data.get("username")
    email = request.data.get("email")
    password = request.data.get("password")

    if not username or not email or not password:
        return Response(
            {"error": "All fields are required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if User.objects.filter(username=username).exists():
        return Response(
            {"error": "Username already exists"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if User.objects.filter(email=email).exists():
        return Response(
            {"error": "Email already exists"},
            status=status.HTTP_400_BAD_REQUEST
        )

    user = User.objects.create_user(
        username=username,
        email=email,
        password=password
    )

    refresh = RefreshToken.for_user(user)

    response = Response({
        "message": "User registered successfully",
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "status": "pending",
            "profile_image": None,
            "is_staff": user.is_staff
        }
    }, status=status.HTTP_201_CREATED)

    response.set_cookie(
        key="access",
        value=str(refresh.access_token),
        httponly=True,
        secure=False,
        samesite="Lax"
    )

    response.set_cookie(
        key="refresh",
        value=str(refresh),
        httponly=True,
        secure=False,
        samesite="Lax"
    )

    return response


@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):

    username = request.data.get("username")
    password = request.data.get("password")

    user = authenticate(username=username, password=password)

    if user is None:
        return Response(
            {"error": "Invalid credentials"},
            status=status.HTTP_401_UNAUTHORIZED
        )

    refresh = RefreshToken.for_user(user)

    response = Response({
        "message": "Login successful",
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "status": user.profile.status if hasattr(user, 'profile') else "active",
            "profile_image": user.profile.profile_image if hasattr(user, 'profile') else None
        }
    })

    response.set_cookie(
        key="access",
        value=str(refresh.access_token),
        max_age=60 * 60 * 24 * 7,
        httponly=True,
        secure=False,
        samesite="Lax"
    )

    response.set_cookie(
        key="refresh",
        value=str(refresh),
        max_age=60 * 60 * 24 * 7,
        httponly=True,
        secure=False,
        samesite="Lax"
    )

    return response

    
@api_view(['POST'])
@permission_classes([AllowAny])
def refresh_view(request):
    refresh_token = request.COOKIES.get("refresh")

    if not refresh_token:
        return Response({"error": "No refresh token"}, status=401)

    try:
        refresh = RefreshToken(refresh_token)

        # Generate new access token
        new_access = str(refresh.access_token)

        # If ROTATE_REFRESH_TOKENS = True in settings, also get the new refresh token.
        # If rotation is OFF, we reuse the same refresh token string.
        try:
            # This works when ROTATE_REFRESH_TOKENS = True
            refresh.blacklist()
            new_refresh = str(RefreshToken.for_user(
                User.objects.get(id=refresh["user_id"])
            ))
        except Exception:
            # Rotation not enabled — reuse the existing refresh token
            new_refresh = refresh_token

        response = Response({"message": "Token refreshed"})

        response.set_cookie(
            key="access",
            value=new_access,
            httponly=True,
            secure=False,       # set True in production (HTTPS)
            samesite="Lax",
        )

        response.set_cookie(
            key="refresh",
            value=new_refresh,
            httponly=True,
            secure=False,       # set True in production (HTTPS)
            samesite="Lax",
        )

        return response

    except Exception:
        # Refresh token is expired or invalid — delete both cookies
        response = Response({"error": "Invalid or expired refresh token"}, status=401)
        response.delete_cookie("access")
        response.delete_cookie("refresh")
        return response

@api_view(['POST'])
def logout_view(request):
    response = Response({"message": "Logged out"})
    response.delete_cookie("access")
    response.delete_cookie("refresh")
    return response

@api_view(['GET'])
def me_view(request):
    user = request.user
    if not user.is_authenticated:
        return Response({"error": "Not authenticated"}, status=401)
    
    return Response({
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "status": user.profile.status if hasattr(user, 'profile') else "active",
            "profile_image": user.profile.profile_image if hasattr(user, 'profile') else None
        }
    })

@api_view(['POST'])
def update_profile_image(request):
    user = request.user
    if not user.is_authenticated:
        return Response({"error": "Not authenticated"}, status=401)
    
    image_data = request.data.get('profile_image')
    if hasattr(user, 'profile'):
        user.profile.profile_image = image_data
        user.profile.save()
    
    return Response({"message": "Profile updated", "profile_image": image_data})

@api_view(['GET'])
def admin_users_view(request):
    user = request.user
    if not user.is_authenticated or not user.is_staff:
        return Response({"error": "Admin access required"}, status=403)
    
    users = User.objects.select_related('profile').all().order_by('-date_joined')
    user_data = []
    for u in users:
        user_data.append({
            "id": u.id,
            "username": u.username,
            "email": u.email,
            "status": u.profile.status if hasattr(u, 'profile') else "active",
            "profile_image": u.profile.profile_image if hasattr(u, 'profile') else None,
            "is_staff": u.is_staff
        })
    return Response({"users": user_data})

@api_view(['POST'])
def admin_approve_user(request, user_id):
    user = request.user
    if not user.is_authenticated or not user.is_staff:
        return Response({"error": "Admin access required"}, status=403)
    
    try:
        target_user = User.objects.get(id=user_id)
        if hasattr(target_user, 'profile'):
            target_user.profile.status = 'active'
            target_user.profile.save()
        return Response({"message": "User approved successfully", "status": "active"})
    except User.DoesNotExist:
        return Response({"error": "User not found"}, status=404)

@api_view(['GET'])
def monthly_revenue_growth_view(request):
    data = get_monthly_revenue_growth()
    return Response(data)


@api_view(['GET'])
def dashboard_kpis_view(request):
    return Response(get_dashboard_kpis())



@api_view(['GET'])
def revenue_over_time_view(request):
    data = get_revenue_over_time()
    return Response(data)


@api_view(['GET'])
def sales_by_category_view(request):
    data = get_sales_by_category()
    return Response(data)


@api_view(['GET'])
def revenue_by_region_view(request):
    data = get_revenue_by_region()
    return Response(data)


@api_view(['GET'])
def payment_distribution_view(request):
    data = get_payment_distribution()
    return Response(data)


# =========================
# ✅ ANALYTICS PAGE
# =========================

@api_view(['GET'])
def monthly_growth_view(request):
    data = get_monthly_growth()
    return Response(data)


@api_view(['GET'])
def ranked_categories_view(request):
    data = get_ranked_categories()
    return Response(data)


# =========================
# ✅ PRODUCTS PAGE
# =========================

@api_view(['GET'])
def top_products_view(request):
    data = get_top_products()
    return Response(data)


# =========================
# ✅ REGIONS PAGE
# =========================

@api_view(['GET'])
def ranked_regions_view(request):
    data = get_ranked_regions()
    return Response(data)


# =========================
# ✅ ORDERS PAGE
# =========================

@api_view(['GET'])
def orders_view(request):
    limit = request.GET.get('limit', 10)
    data = get_orders(limit=int(limit))
    return Response(data)

@api_view(['GET'])
def get_category_performance_view(request):
    data = get_category_performance()
    return Response(data)

@api_view(['GET'])
def get_regional_quarter_performance_view(request):
    data = get_regional_quarter_performance()
    return Response(data)

@api_view(['GET'])
def get_recent_daily_units_view(request):
    data = get_recent_daily_units()
    return Response(data)