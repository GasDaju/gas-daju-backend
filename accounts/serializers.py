
from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        min_length=8
    )

    class Meta:
        model = User
        fields = [
            'full_name',
            'business_name',
            'username',
            'email',
            'phone_number',
            'location',
            'password',
            'role'
        ]
        extra_kwargs = {
            'username': {'required': False},
            'full_name': {'required': True},
            'business_name': {'required': False},
            'location': {'required': True},
        }

    def create(self, validated_data):
        username = validated_data.pop('username', None)

        if not username:
            username = validated_data['phone_number']

        user = User.objects.create_user(
            username=username,
            email=validated_data['email'],
            phone_number=validated_data['phone_number'],
            password=validated_data['password'],
            role=validated_data['role'],
            full_name=validated_data['full_name'],
            business_name=validated_data.get('business_name'),
            location=validated_data['location']
        )

        return user


class ProfileUpdateSerializer(serializers.Serializer):
    """
    Updates the user's profile fields and, optionally, their password in a
    single request. All profile fields are optional (partial update); the
    password is only changed when a new password is supplied together with
    the current one.
    """

    full_name = serializers.CharField(
        required=False, allow_blank=True, max_length=150
    )
    business_name = serializers.CharField(
        required=False, allow_blank=True, max_length=255
    )
    email = serializers.EmailField(required=False)
    phone_number = serializers.CharField(
        required=False, allow_blank=False, max_length=15
    )
    location = serializers.CharField(
        required=False, allow_blank=True, max_length=255
    )

    # Optional password change. `current_password` is accepted as an alias
    # for `old_password`.
    old_password = serializers.CharField(required=False, write_only=True)
    current_password = serializers.CharField(required=False, write_only=True)
    new_password = serializers.CharField(
        required=False, write_only=True, min_length=8
    )
    confirm_password = serializers.CharField(required=False, write_only=True)

    PROFILE_FIELDS = (
        'full_name',
        'business_name',
        'email',
        'phone_number',
        'location',
    )

    def validate(self, attrs):
        user = self.context['request'].user

        old_password = attrs.get('old_password') or attrs.get('current_password')
        new_password = attrs.get('new_password')
        confirm_password = attrs.get('confirm_password')

        if old_password or new_password or confirm_password:
            if not old_password:
                raise serializers.ValidationError({
                    'old_password': 'Current password is required to change the password.'
                })
            if not new_password:
                raise serializers.ValidationError({
                    'new_password': 'New password is required.'
                })
            if confirm_password is not None and confirm_password != new_password:
                raise serializers.ValidationError({
                    'confirm_password': 'New passwords do not match.'
                })
            if not user.check_password(old_password):
                raise serializers.ValidationError({
                    'old_password': 'Current password is incorrect.'
                })
            if old_password == new_password:
                raise serializers.ValidationError({
                    'new_password': 'New password must be different from the current password.'
                })

            try:
                validate_password(new_password, user)
            except DjangoValidationError as exc:
                raise serializers.ValidationError({
                    'new_password': list(exc.messages)
                })

        email = attrs.get('email')
        if email and User.objects.filter(email=email).exclude(pk=user.pk).exists():
            raise serializers.ValidationError({
                'email': 'A user with this email already exists.'
            })

        phone_number = attrs.get('phone_number')
        if phone_number and phone_number != user.phone_number:
            if User.objects.filter(phone_number=phone_number).exclude(pk=user.pk).exists():
                raise serializers.ValidationError({
                    'phone_number': 'A user with this phone number already exists.'
                })
            # Registration uses the phone number as the username, so keep
            # the login identifier in sync when the phone number changes.
            if user.username == user.phone_number and User.objects.filter(
                username=phone_number
            ).exclude(pk=user.pk).exists():
                raise serializers.ValidationError({
                    'phone_number': 'A user with this phone number already exists.'
                })

        attrs['old_password'] = old_password
        return attrs

    @transaction.atomic
    def update(self, instance, validated_data):
        new_password = validated_data.pop('new_password', None)
        validated_data.pop('old_password', None)
        validated_data.pop('current_password', None)
        validated_data.pop('confirm_password', None)

        old_phone_number = instance.phone_number

        for field in self.PROFILE_FIELDS:
            if field in validated_data:
                setattr(instance, field, validated_data[field])

        if (
            'phone_number' in validated_data
            and instance.username == old_phone_number
        ):
            instance.username = instance.phone_number

        if new_password:
            instance.set_password(new_password)

        instance.save()
        return instance
