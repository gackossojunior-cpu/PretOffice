from decimal import Decimal

from rest_framework import serializers

from .models import Borrower
from prets.models import LoanApplication


class BorrowerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Borrower
        fields = (
            "id",
            "first_name",
            "last_name",
            "phone",
            "email",
            "address",
            "national_id",
            "occupation",
            "proof_of_address",
            "created_at",
            "update_at",
        )
        read_only_fields = ("id", "created_at", "update_at")


class PublicBorrowerApplicationSerializer(serializers.ModelSerializer):

    amount_requested = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=Decimal("0.01"),
    )

    duration_months = serializers.IntegerField(
        min_value=1,
        max_value=600,
    )

    purpose = serializers.CharField(
        required=False,
        allow_blank=True,
    )

    class Meta:
        model = Borrower
        fields = (
            "first_name",
            "last_name",
            "phone",
            "email",
            "address",
            "national_id",
            "occupation",
            "proof_of_address",
            "amount_requested",
            "duration_months",
            "purpose",
        )

    def validate_proof_of_address(self, value):
        if value.size > 5 * 1024 * 1024:
            raise serializers.ValidationError(
                "Le justificatif ne doit pas dépasser 5 Mo."
            )

        allowed_types = [
            "image/jpeg",
            "image/png",
            "image/webp",
        ]

        if value.content_type not in allowed_types:
            raise serializers.ValidationError(
                "Le justificatif doit être une image JPEG, PNG ou WebP."
            )

        return value

    def create(self, validated_data):
        lender = validated_data.pop("lender")

        amount = validated_data.pop("amount_requested")
        duration = validated_data.pop("duration_months")
        purpose = validated_data.pop("purpose", "")

        borrower = Borrower.objects.create(
            lender=lender,
            **validated_data,
        )

        self.application = LoanApplication.objects.create(
            borrower=borrower,
            lender=lender,
            amount_requested=amount,
            duration_months=duration,
            interest_rate=Decimal("0.00"),
            purpose=purpose,
        )

        return borrower