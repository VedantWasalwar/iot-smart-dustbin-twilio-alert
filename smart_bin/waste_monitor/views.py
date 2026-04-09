from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .email_utils import send_bin_full_email_alert
from .models import AlertLog, WasteData
from .serializers import WasteDataCreateSerializer, WasteDataSerializer


# 🔥 Threshold (cm)
FULL_THRESHOLD_CM = 15.0


# ✅ STATUS LOGIC
def get_status_for_distance(distance_cm: float) -> str:
    return (
        WasteData.STATUS_FULL
        if distance_cm < FULL_THRESHOLD_CM
        else WasteData.STATUS_EMPTY
    )


# ===============================
# 📡 DATA FROM PICO (POST API)
# ===============================
@method_decorator(csrf_exempt, name="dispatch")
class DataIngestView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        # ✅ Validate incoming data
        serializer = WasteDataCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        distance = float(serializer.validated_data["distance"])
        status = get_status_for_distance(distance)

        # ✅ Get last record
        last_entry = WasteData.objects.order_by("-timestamp").first()
        last_status = last_entry.status if last_entry else None

        # ✅ Save new data
        new_entry = WasteData.objects.create(
            distance=distance,
            status=status
        )

        email_sent = False

        # 🔥 FIXED EMAIL LOGIC
        # Case 1: First time FULL
        # Case 2: EMPTY → FULL
        if (
            (last_status is None and status == WasteData.STATUS_FULL)
            or
            (last_status == WasteData.STATUS_EMPTY and status == WasteData.STATUS_FULL)
        ):
            timestamp_iso = timezone.localtime(new_entry.timestamp).isoformat()

            email_sent = send_bin_full_email_alert(
                status=status,
                threshold_cm=FULL_THRESHOLD_CM,
                timestamp_iso=timestamp_iso,
            )

            if email_sent:
                AlertLog.objects.create(waste_data=new_entry)

        # ✅ Response to Pico
        return Response(
            {
                "success": True,
                "distance": new_entry.distance,
                "status": new_entry.status,
                "timestamp": new_entry.timestamp,
                "email_sent": email_sent,
            }
        )


# ===============================
# 📊 LATEST STATUS (GET API)
# ===============================
class LatestStatusView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        latest = WasteData.objects.order_by("-timestamp").first()

        if not latest:
            return Response(
                {
                    "distance": None,
                    "status": None,
                    "timestamp": None,
                    "last_alert_sent": None,
                }
            )

        last_alert = AlertLog.objects.order_by("-sent_at").first()

        data = WasteDataSerializer(latest).data
        data["last_alert_sent"] = (
            last_alert.sent_at if last_alert else None
        )

        return Response(data)