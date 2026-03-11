import asyncio
from bleak import BleakScanner, BleakClient

# Allowed commands
COMMANDS = {
    "1": "CMD_START",
}

received_queue = asyncio.Queue()

def notification_handler(sender, data):
    """Handles incoming data from Teensy"""
    msg = data.decode(errors="ignore")
    print(f"\nReceived from Teensy: {msg}")
    received_queue.put_nowait(msg)


async def scan_devices():
    print("\nScanning for Bluetooth devices...\n")

    devices = await BleakScanner.discover(timeout=6)

    for i, d in enumerate(devices):
        name = d.name or "Unknown Device"
        print(f"{i}: {name} [{d.address}]")

    return devices


async def main():

    devices = await scan_devices()

    choice = int(input("\nSelect Teensy device: "))
    device = devices[choice]

    print(f"\nConnecting to {device.name}...\n")

    async with BleakClient(device.address) as client:

        print("Connected!\n")

        write_char = None
        notify_char = None

        # Discover services
        for service in client.services:
            for char in service.characteristics:

                if "write" in char.properties and write_char is None:
                    write_char = char.uuid

                if "notify" in char.properties and notify_char is None:
                    notify_char = char.uuid

        if write_char is None:
            print("No writable characteristic found.")
            return

        print("Write characteristic:", write_char)

        if notify_char:
            print("Notify characteristic:", notify_char)
            await client.start_notify(notify_char, notification_handler)
        else:
            print("No notify characteristic found (cannot receive data).")

        while True:

            print("\nCommands:")
            print("1 → START")
            print("q → quit")

            cmd = input("\nEnter command: ")

            if cmd == "q":
                break

            if cmd not in COMMANDS:
                print("Invalid command")
                continue

            message = COMMANDS[cmd]
            await client.write_gatt_char(write_char, message.encode())

            print(f"Sent command: {message}")

            # Wait for Teensy response
            if notify_char:
                try:
                    incoming = await asyncio.wait_for(received_queue.get(), timeout=5)

                    # Placeholder processing (middleware later)
                    processed = incoming.upper()

                    print(f"Processed data: {processed}")

                    # Echo back
                    await client.write_gatt_char(write_char, processed.encode())

                    print("Echo sent back to Teensy")

                except asyncio.TimeoutError:
                    print("No response from Teensy")

        if notify_char:
            await client.stop_notify(notify_char)

asyncio.run(main())