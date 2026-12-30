# Banked 1.4 driver sources

This SDK contains the driver assembly sources, the leaf package helper and a sample service client. The service and registration offsets belong to the selected system map. Use the ready-made system and provider pair in the matching platform kit for normal use. See DRIVERS.md at the kit root.

For a source build, check out the commit in SOURCE.txt. The driver builder and provider packaging logic are in tools/build_banked_drivers.py and tools/banked_driver_media.py. The release uses packaging/banked-1.4/build.sh with the existing platform inputs. Driver source fragments depend on the staging step and generated addresses. The SDK does not include firmware or a complete OS build environment.
