# Advent village checklist

- [x] Buy the five boards and order the power adapter and inlet.
- [x] Update the layout, 3D preview and wiring plan for the new base.
- [x] Verify the print plates and print the House 01 prototype and LED holder.
- [x] Test the controller with the blink program.
- [x] Replace the solid roof models with hollow roofs after the print trouble.
- [ ] Print one [hollow House 01 roof](outputs/prototype/roof-gable-end-down.stl) with a 5 mm outer brim. Check the corners and test the fit with a wrapped gift.
- [ ] Print the rest from the [individual hollow roof STLs](outputs/house-roofs).
- [ ] Print the remaining house bodies. Check that a rear roof lifts off under the shelf.
- [ ] Print the street lamp caps separately.
- [ ] Run the House 01 bench test below. You can start while the roofs print.
- [ ] Cut and dry-fit the base and rear step. Check electronics clearance and test one removable joint before drilling.
- [ ] Drill the LED holes, fit the holders and wire the lights. Test the lamps and power supply.
- [ ] Program and test the daily reveal at 07:00 Zurich time.
- [ ] Set up the village and fill the houses in Advent order for December 1.

## Next up: House 01 bench test

1. [ ] Gather the XIAO ESP32S3, USB-C data cable, RUNCCI-YUN level shifter, three SK6812 RGBW pixels, a 330 Ω resistor, a 1000 µF / 10 V capacitor, jumpers and a regulated 5 V supply. For the first test, cut one short section of three consecutive pixels at the marked cut lines. [Bench wiring diagram](wiring/bench-wiring.svg)
2. [ ] Wire with power off. Power the XIAO by USB-C and share ground with the LED supply. Leave the XIAO **5V pad** open. Connect XIAO 3V3 to shifter LV, external 5 V to HV and the strip, and **D2 → LV1 → HV1 → 330 Ω → first DIN**. Put the capacitor across the strip power near the first pixel, negative to ground. If your supply has a current limit, start at **5.00 V / 0.30 A**. Verify polarity before switching on. [Wiring and supply notes](ELECTRICAL.md#controller-and-buffer)
3. [x] Upload the House 01 test firmware and confirm all three pixels light up automatically. [Test firmware instructions](../firmware/README.md#house-01-three-pixel-test)
   - [ ] Confirm the color order and measure the current at a steady brightness before scaling up. [Bench checks](ELECTRICAL.md#power-budget-and-bench-test)
4. [ ] Once the strip works, separate the three pixels and wire **front → left → right**, with each DOUT feeding the next DIN and 5 V/GND shared. Drill the 9 mm wood offcut using the [full-size template](outputs/base/house-01-drill-template.svg) and fit your printed holder. Check each window and the star with the diffusers, roof and gift in place. Look for light leaks. [House 01 assembly steps](wiring/DECK.md#build-the-sample)
