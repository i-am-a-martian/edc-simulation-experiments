<Qucs Schematic 26.2.0>
<Properties>
  <View=0,0,1100,700,1,0,0>
  <Grid=10,10,1>
  <DataSet=junction_cv.dat>
  <DataDisplay=junction_cv.dpl>
  <OpenDisplay=0>
</Properties>
<Symbol>
</Symbol>
<Components>
  <Vdc V1 1 150 210 -56 -12 0 1 "0 V" 0>
  <Vac V2 1 150 310 -60 -14 0 1 "10 mV" 0 "1 MHz" 0 "0" 0 "0" 0 "0" 0 "0" 0>
  <GND * 1 150 340 0 0 0 0>
  <IProbe Pr1 1 300 170 -14 -48 0 0>
  <Diode D1 1 440 250 18 -20 0 3 "1e-14 A" 0 "1" 0 "3.04 pF" 1 "0.5" 0 "0.775 V" 0 "0.5" 0 "0.0 fF" 0 "0.0" 0 "2.0" 0 "0.0 Ohm" 0 "0.0 ps" 0 "0" 0 "0.0" 0 "1.0" 0 "1.0" 0 "1000" 0 "1 mA" 0 "26.85" 0 "3.0" 0 "1.11" 0 "0.0" 0 "0.0" 0 "0.0" 0 "0.0" 0 "0.0" 0 "0.0" 0 "27" 0 "1.0" 0 "normal" 0 "yes" 0 "Generic" 0 "Generic" 0>
  <GND * 1 440 310 0 0 0 0>
  <.AC AC1 1 120 420 0 26 0 0 "lin" 0 "1 MHz" 0 "1 MHz" 0 "1" 0 "no" 0>
  <.SW SW1 1 330 430 0 51 0 0 "AC1" 0 "lin" 0 "V1" 0 "0 V" 0 "5 V" 0 "51" 0>
  <Eqn Eqn1 1 520 450 -30 15 0 0 "Cj=imag(Pr1.i)/(2*pi*1e4)*1e12" 0 "yes" 0>
</Components>
<Wires>
  <150 240 150 280 "" 0 0 0>
  <150 180 150 170 "" 0 0 0>
  <150 170 270 170 "" 0 0 0>
  <330 170 440 170 "" 0 0 0>
  <440 170 440 220 "" 0 0 0>
  <440 280 440 310 "" 0 0 0>
</Wires>
<Diagrams>
  <Tab 650 590 250 380 3 #c0c0c0 1 00 1 0 1 1 1 0 1 1 1 0 1 51 315 0 225 1 0 0 "" "" "">
	<"ngspice/ac.cj" #0000ff 0 3 0 0 0>
  </Tab>
</Diagrams>
<Paintings>
</Paintings>
