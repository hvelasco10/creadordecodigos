import schedule
import time
from datetime import datetime, date, timedelta
from airbnb_cal import get_reservations_starting_in, get_all_upcoming_reservations
from tuya_client import generate_temp_password, get_device_info
from notifier import send_email


def process_upcoming_reservations():
    print(f"\n{'='*50}")
    print(f"🔍 Revisando reservas — {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print(f"{'='*50}")

    reservations = get_reservations_starting_in(days=2)

    if not reservations:
        print("ℹ️  No hay reservas que inicien en 2 días.")
        return

    for res in reservations:
        print(f"\n👤 Procesando: {res['guest_name']} — {res['property_name']}")
        print(f"   Check-in:  {res['checkin']}")
        print(f"   Check-out: {res['checkout']}")

        try:
            # Timestamps en milisegundos (inicio del día de check-in, fin del día de check-out)
            start_ts = int(datetime.combine(res["checkin"], datetime.min.time()).timestamp() * 1000)
            end_ts = int(datetime.combine(res["checkout"], datetime.min.time()).timestamp() * 1000)

            print(f"🔑 Generando código temporal en cerradura...")
            code = generate_temp_password(
                device_id=res["device_id"],
                name=f"{res['guest_name'][:20]}",
                start_ts=start_ts,
                end_ts=end_ts,
            )
            print(f"✅ Código generado: {code}")

            # Enviar por email
            send_email(
                to_email=res["email"],
                guest_name=res["guest_name"],
                checkin=res["checkin"],
                checkout=res["checkout"],
                code=code,
                property_name=res["property_name"],
            )

        except Exception as e:
            print(f"❌ Error procesando {res['guest_name']}: {e}")


def test_connection():
    """Prueba que las credenciales Tuya sean válidas."""
    print("\n🧪 Probando conexión con Tuya API...")
    import os
    device_id = os.getenv("TUYA_DEVICE_ID_1")
    try:
        info = get_device_info(device_id)
        if info.get("success"):
            print(f"✅ Conexión exitosa!")
            print(f"   Dispositivo: {info['result'].get('name', 'Sin nombre')}")
            print(f"   Online: {info['result'].get('online', False)}")
        else:
            print(f"⚠️  Respuesta inesperada: {info}")
    except Exception as e:
        print(f"❌ Error de conexión: {e}")


def show_upcoming():
    """Muestra todas las reservas próximas (modo debug)."""
    print("\n📅 Reservas próximas (30 días):")
    reservations = get_all_upcoming_reservations(days_ahead=30)
    if not reservations:
        print("   No hay reservas próximas.")
    for r in reservations:
        print(f"   [{r['days_until']} días] {r['checkin']} → {r['checkout']} | {r['guest_name']} | {r['property_name']}")


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        if sys.argv[1] == "test":
            # Prueba la conexión con Tuya
            test_connection()
        elif sys.argv[1] == "upcoming":
            # Muestra reservas próximas
            show_upcoming()
        elif sys.argv[1] == "run":
            # Ejecuta el proceso una sola vez (sin scheduler)
            process_upcoming_reservations()
    else:
        # Modo producción: corre cada hora
        print("🚀 Iniciando scheduler — revisión cada hora")
        test_connection()
        show_upcoming()
        process_upcoming_reservations()  # Ejecutar inmediatamente al iniciar

        schedule.every().hour.do(process_upcoming_reservations)
        while True:
            schedule.run_pending()
            time.sleep(60)
