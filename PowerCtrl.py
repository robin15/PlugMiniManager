import asyncio
from bleak import BleakClient

# Plug Mini BLE MACアドレスは呼び出し側から指定
CHARACTERISTIC_UUID = "cba20002-224d-11e6-9fb8-0002a5d5c51b"

COMMAND_ON  = bytearray([0x57, 0x0f, 0x50, 0x01, 0x01, 0x80])
COMMAND_OFF = bytearray([0x57, 0x0f, 0x50, 0x01, 0x01, 0x00])

async def control_plug(command, mac):
    async with BleakClient(mac) as client:
        if client.is_connected:
            await client.write_gatt_char(CHARACTERISTIC_UUID, command, response=True)
            print(f"[{mac}] コマンド送信完了")
        else:
            print(f"[{mac}] 接続失敗")

async def get_plug_status(mac):
    async with BleakClient(mac) as client:
        if client.is_connected:
            value = await client.read_gatt_char(CHARACTERISTIC_UUID)
            if value[-1] == 0x80:
                return "ON"
            else:
                return "OFF"
        else:
            return "UNKNOWN"
