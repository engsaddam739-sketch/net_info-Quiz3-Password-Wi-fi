import socket
import uuid
import subprocess
import json
import sys
from urllib.request import urlopen, Request
from urllib.error import URLError

def get_public_ip():
    try:
        # استخدم خدمة عامة لإرجاع الـ IP كـ JSON
        req = Request("https://api.ipify.org?format=json", headers={"User-Agent": "Mozilla/5.0"})
        with urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode())
            return data.get("ip")
    except URLError:
        return None
    except Exception:
        return None

def get_local_ip():
    try:
        # الطريقة الآمنة للحصول على الـ IP المحلي
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(0.5)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        # fallback
        try:
            return socket.gethostbyname(socket.gethostname())
        except Exception:
            return None

def get_mac_address():
    try:
        mac_int = uuid.getnode()
        mac_hex = ":".join(f"{(mac_int >> ele) & 0xff:02x}" for ele in range(40, -1, -8))
        return mac_hex
    except Exception:
        return None

def get_current_wifi_ssid():
    try:
        out = subprocess.check_output(["netsh", "wlan", "show", "interfaces"], encoding="utf-8", errors="ignore")
        for line in out.splitlines():
            line = line.strip()
            if line.lower().startswith("ssid") and " : " in line:
                # مثال: SSID                   : MyWiFi
                return line.split(":", 1)[1].strip()
        return None
    except Exception:
        return None

def get_wifi_password_for_profile(profile_name):
    try:
        out = subprocess.check_output(
            ["netsh", "wlan", "show", "profile", f"name={profile_name}", "key=clear"],
            encoding="utf-8",
            errors="ignore"
        )
        key_content = None
        for line in out.splitlines():
            line = line.strip()
            # مثال: Key Content            : my-secret-password
            if line.lower().startswith("key content") and ":" in line:
                key_content = line.split(":", 1)[1].strip()
                break
        return key_content
    except subprocess.CalledProcessError:
        return None
    except Exception:
        return None

def list_wifi_profiles():
    try:
        out = subprocess.check_output(["netsh", "wlan", "show", "profiles"], encoding="utf-8", errors="ignore")
        profiles = []
        for line in out.splitlines():
            line = line.strip()
            if line.lower().startswith("all user profile") and ":" in line:
                profiles.append(line.split(":", 1)[1].strip())
        return profiles
    except Exception:
        return []

def main():
    print("=== System & Network Info ===")
    public_ip = get_public_ip()
    local_ip = get_local_ip()
    mac = get_mac_address()

    print(f"- Public IP: {public_ip or 'غير متاح'}")
    print(f"- Local IP: {local_ip or 'غير متاح'}")
    print(f"- MAC Address: {mac or 'غير متاح'}")

    print("\n=== Wi-Fi Info (اختياري) ===")
    ssid = get_current_wifi_ssid()
    if ssid:
        print(f"- الشبكة الحالية (SSID): {ssid}")
        consent = input("تريد عرض كلمة المرور للشبكة الحالية؟ (y/n): ").strip().lower()
        if consent == "y":
            pwd = get_wifi_password_for_profile(ssid)
            print(f"- كلمة مرور الشبكة الحالية: {pwd or 'غير متاحة/محمية'}")
    else:
        print("- لا توجد شبكة متصلة حالياً أو لم يتم التعرف عليها.")

    more = input("\nتريد اختيار شبكة أخرى من الملفات المحفوظة؟ (y/n): ").strip().lower()
    if more == "y":
        profiles = list_wifi_profiles()
        if not profiles:
            print("- لا توجد ملفات شبكات محفوظة أو يتطلب صلاحيات مناسبة.")
        else:
            print("\nالشبكات المحفوظة:")
            for i, p in enumerate(profiles, 1):
                print(f"  {i}. {p}")
            try:
                idx = int(input("اختر رقم الشبكة: ").strip())
                if 1 <= idx <= len(profiles):
                    chosen = profiles[idx - 1]
                    pwd = get_wifi_password_for_profile(chosen)
                    print(f"- SSID: {chosen}")
                    print(f"- كلمة المرور: {pwd or 'غير متاحة/محمية'}")
                else:
                    print("- اختيار غير صالح.")
            except ValueError:
                print("- اختيار غير صالح.")
    print("\nتم.")

if __name__ == "__main__":
    if sys.platform != "win32":
        print("هذا السكربت موجه لويندوز. على لينكس/ماك استخدم أوامر مثل 'nmcli' أو 'security' حسب النظام.")
    main()