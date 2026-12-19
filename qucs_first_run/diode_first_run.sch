<Qucs Schematic 26.2.0>
<Properties>
  <View=0,0,1000,600,1,0,0>
  <Grid=10,10,1>
  <DataSet=diode_first_run.dat>
  <DataDisplay=diode_first_run.dpl>
  <OpenDisplay=0>
</Properties>
<Symbol>
</Symbol>
<Components>
  <Vdc V1 1 120 240 -56 -12 0 1 "0 V" 0>
  <GND * 1 120 270 0 0 0 0>
  <IProbe Pr1 1 250 170 -14 -48 0 0>
  <Diode D1 1 380 240 18 -20 0 1 "1e-15 A" 1 "1" 1 "10 fF" 0 "0.5" 0 "0.7 V" 0 "0.5" 0 "0.0 fF" 0 "0.0" 0 "2.0" 0 "0.0 Ohm" 0 "0.0 ps" 0 "0" 0 "0.0" 0 "1.0" 0 "1.0" 0 "1000" 0 "1 mA" 0 "26.85" 0 "3.0" 0 "1.11" 0 "0.0" 0 "0.0" 0 "0.0" 0 "0.0" 0 "0.0" 0 "0.0" 0 "26.85" 0 "1.0" 0 "normal" 0 "yes" 0 "Generic" 0 "Generic" 0>
  <GND * 1 380 270 0 0 0 0>
  <.DC DC1 1 90 360 0 33 0 0 "26.85" 0 "0.001" 0 "1 pA" 0 "1 uV" 0 "no" 0 "150" 0 "no" 0 "none" 0 "CroutLU" 0>
  <.SW SW1 1 290 370 0 51 0 0 "DC1" 1 "lin" 1 "V1" 1 "0 V" 1 "0.8 V" 1 "81" 1>
</Components>
<Wires>
  <120 210 120 170 "" 0 0 0>
  <120 170 220 170 "" 0 0 0>
  <280 170 380 170 "" 0 0 0>
  <380 170 380 210 "" 0 0 0>
</Wires>
<Diagrams>
  <Rect 520 450 380 280 3 #c0c0c0 1 00 1 0 0.1 0.8 1 0 0.005 0.03 1 -1 0.5 1 315 0 225 1 0 0 "V1 (V)" "I (A)" "">
	<"ngspice/sw1.i(vpr1)" #0000ff 2 3 0 0 0>
  </Rect>
</Diagrams>
<Paintings>
</Paintings>
