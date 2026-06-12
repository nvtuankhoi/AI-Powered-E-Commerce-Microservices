from django.contrib.auth import authenticate, get_user_model
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()


def generate_tokens_for_user(user: User) -> dict[str, str]:
    refresh = RefreshToken.for_user(user)
    # Thêm custom claims để các microservice khác có thể đọc
    refresh['user_id'] = user.id
    refresh['role'] = user.role
    refresh.access_token['user_id'] = user.id
    refresh.access_token['role'] = user.role
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }


class RegisterSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(write_only=True, min_length=8, style={'input_type': 'password'})

    class Meta:
        model = User
        fields = (
            'username',
            'email',
            'password',
            'first_name',
            'last_name',
            'phone',
            'address',
            'avatar_url',
        )
        extra_kwargs = {
            'first_name': {'required': False, 'allow_blank': True},
            'last_name': {'required': False, 'allow_blank': True},
            'phone': {'required': False, 'allow_blank': True},
            'address': {'required': False, 'allow_blank': True},
            'avatar_url': {'required': False, 'allow_blank': True},
        }

    def validate_username(self, value: str) -> str:
        username = value.strip()
        if User.objects.filter(username__iexact=username).exists():
            raise serializers.ValidationError('Username is already in use.')
        return username

    def validate_email(self, value: str) -> str:
        email = value.strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError('Email is already in use.')
        return email

    def create(self, validated_data: dict) -> User:
        password = validated_data.pop('password')
        user = User.objects.create_user(password=password, role='customer', **validated_data)
        self._tokens = generate_tokens_for_user(user)
        return user

    @property
    def tokens(self) -> dict[str, str]:
        return getattr(self, '_tokens', {})


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True, trim_whitespace=False, style={'input_type': 'password'})

    def validate(self, attrs: dict) -> dict:
        username = attrs.get('username', '').strip()
        password = attrs.get('password')
        request = self.context.get('request')

        user = authenticate(request=request, username=username, password=password)
        if user is None and '@' in username:
            matched_user = User.objects.filter(email__iexact=username).first()
            if matched_user is not None:
                user = authenticate(request=request, username=matched_user.username, password=password)

        if user is None:
            raise serializers.ValidationError({'detail': 'Invalid credentials.'})
        if not user.is_active:
            raise serializers.ValidationError({'detail': 'User account is disabled.'})

        attrs['user'] = user
        attrs['tokens'] = generate_tokens_for_user(user)
        return attrs


class UserSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(write_only=True, required=False, min_length=8, style={'input_type': 'password'})

    class Meta:
        model = User
        fields = (
            'id',
            'username',
            'email',
            'first_name',
            'last_name',
            'role',
            'phone',
            'address',
            'avatar_url',
            'is_active',
            'is_staff',
            'is_superuser',
            'last_login',
            'date_joined',
            'created_at',
            'updated_at',
            'password',
        )
        read_only_fields = (
            'id',
            'is_staff',
            'is_superuser',
            'last_login',
            'date_joined',
            'created_at',
            'updated_at',
        )

    def validate_username(self, value: str) -> str:
        username = value.strip()
        queryset = User.objects.filter(username__iexact=username)
        if self.instance is not None:
            queryset = queryset.exclude(pk=self.instance.pk)
        if queryset.exists():
            raise serializers.ValidationError('Username is already in use.')
        return username

    def validate_email(self, value: str) -> str:
        email = value.strip().lower()
        queryset = User.objects.filter(email__iexact=email)
        if self.instance is not None:
            queryset = queryset.exclude(pk=self.instance.pk)
        if queryset.exists():
            raise serializers.ValidationError('Email is already in use.')
        return email

    def validate(self, attrs: dict) -> dict:
        request = self.context.get('request')
        if self.instance is not None and request is not None and not request.user.is_staff:
            for field in ('role', 'is_active'):
                if field in attrs and attrs[field] != getattr(self.instance, field):
                    raise serializers.ValidationError({field: 'You do not have permission to change this field.'})
        return attrs

    def create(self, validated_data: dict) -> User:
        password = validated_data.pop('password', None)
        user = User(**validated_data)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save()
        return user

    def update(self, instance: User, validated_data: dict) -> User:
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class UserListSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'role', 'is_active', 'created_at')
        read_only_fields = fields
