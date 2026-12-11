<Qucs Schematic 26.2.0>
<Properties>
  <View=0,0,1100,700,1,0,0>
  <Grid=10,10,1>
  <DataSet=junction_cv_line.dat>
  <DataDisplay=junction_cv_line.dpl>
  <OpenDisplay=0>
</Properties>
<Symbol>
</Symbol>
<Components>
  <Vdc V1 1 160 240 -56 -12 0 1 "0 V" 0>
  <GND * 1 160 270 0 0 0 0>
  <Diode D1 1 370 250 18 -20 0 3 "1e-14 A" 0 "1" 0 "3.04 pF" 1 "0.5" 0 "0.775 V" 0 "0.5" 0 "0.0 fF" 0 "0.0" 0 "2.0" 0 "0.0 Ohm" 0 "0.0 ps" 0 "0" 0 "0.0" 0 "1.0" 0 "1.0" 0 "1000" 0 "1 mA" 0 "26.85" 0 "3.0" 0 "1.11" 0 "0.0" 0 "0.0" 0 "0.0" 0 "0.0" 0 "0.0" 0 "0.0" 0 "27" 0 "1.0" 0 "normal" 0 "yes" 0 "Generic" 0 "Generic" 0>
  <GND * 1 370 300 0 0 0 0>
  <.DC DC1 1 110 380 0 33 0 0 "26.85" 0 "0.001" 0 "1 pA" 0 "1 uV" 0 "no" 0 "150" 0 "no" 0 "none" 0 "CroutLU" 0>
  <.SW SW1 1 300 400 0 51 0 0 "DC1" 0 "lin" 0 "V1" 0 "0 V" 0 "5 V" 0 "51" 0>
  <NutmegEq NutmegEq1 1 470 410 -27 16 0 0 "SW1" 0 "Cj=@d1[cd]*1e12" 0>
  <INCLSCR INCLSCR1 1 450 480 -70 18 0 0 "\n.save all @d1[cd]" 0 "" 0 "" 0>
</Components>
<Wires>
  <160 210 160 180 "" 0 0 0>
  <160 180 370 180 "" 0 0 0>
  <370 180 370 220 "" 0 0 0>
  <370 280 370 300 "" 0 0 0>
</Wires>
<Diagrams>
  <Rect 560 390 360 250 3 #c0c0c0 1 00 1 0 1 5 1 0 0.5 3.5 1 -1 0.5 1 315 0 225 1 0 0 "VR (V)" "C (pF)" "">
	<"ngspice/sw1.cj" #0000ff 2 3 0 0 0>
  </Rect>
</Diagrams>
<Paintings>
</Paintings>
