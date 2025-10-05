import asyncio
from bleak import BleakClient

# RX Characteristic UUID
CHARACTERISTIC_UUID = "cba20002-224d-11e6-9fb8-0002a5d5c51b"

# ON/OFFコマンド
COMMAND_ON  = bytearray([0x57, 0x0f, 0x50, 0x01, 0x01, 0x80])
COMMAND_OFF = bytearray([0x57, 0x0f, 0x50, 0x01, 0x01, 0x00])

async def control_plug(command, device_mac):
    async with BleakClient(device_mac) as client:
        if client.is_connected:
            print(f"接続成功: {device_mac}")
            await client.write_gatt_char(CHARACTERISTIC_UUID, command, response=True)
            print("コマンド送信完了")
        else:
            print("接続失敗")

