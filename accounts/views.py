
from .permissions import IsDealer, IsCustomer, IsBusiness
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from .serializers import RegisterSerializer, ProfileUpdateSerializer


def _profile_data(user):
    return {
        "username": user.username,
        "full_name": user.full_name,
        "business_name": user.business_name,
        "email": user.email,
        "phone_number": user.phone_number,
        "location": user.location,
        "role": user.role
    }


def _update_profile(request, require_password=False):
    serializer = ProfileUpdateSerializer(
        instance=request.user,
        data=request.data,
        context={"request": request},
    )
    serializer.is_valid(raise_exception=True)

    if require_password and not serializer.validated_data.get("new_password"):
        return Response(
            {"detail": "A new password is required."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    serializer.save()
    return Response(_profile_data(request.user))


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(_profile_data(request.user))

    def patch(self, request):
        # Updates the profile and, when a new password is included, the
        # password too -- in a single request.
        return _update_profile(request)

    def put(self, request):
        return _update_profile(request)


class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        # Changes the password and applies any profile fields sent in the
        # same request, returning the updated profile.
        return _update_profile(request, require_password=True)


class DealerTestView(APIView):
    permission_classes = [IsDealer]

    def get(self, request):
        return Response({
            "message": "Welcome Dealer!",
            "username": request.user.username,
            "role": request.user.role
        })


class CustomerTestView(APIView):
    permission_classes = [IsCustomer]

    def get(self, request):
        return Response({
            "message": "Welcome Customer!",
            "username": request.user.username,
            "role": request.user.role
        })


class BusinessTestView(APIView):
    permission_classes = [IsBusiness]

    def get(self, request):
        return Response({
            "message": "Welcome Business User!",
            "username": request.user.username,
            "role": request.user.role
        })
