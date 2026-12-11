<Qucs Schematic 26.2.0>
<Properties>
  <View=0,0,1100,640,1,0,0>
  <Grid=10,10,1>
  <DataSet=graded_M033.dat>
  <DataDisplay=graded_M033.dpl>
  <OpenDisplay=0>
</Properties>
<Symbol>
</Symbol>
<Components>
  <Vdc V1 1 160 280 18 -12 0 1 "0 V" 0>
  <GND * 1 160 320 0 0 0 0>
  <Vac V2 1 150 170 18 -26 0 1 "10 mV" 0 "1 MHz" 0 "0" 0 "0" 0 "0" 0 "0" 0>
  <IProbe Pr1 1 290 100 -26 16 0 0>
  <Diode D1 1 440 200 15 -26 0 3 "1e-14 A" 0 "1" 0 "3.04 pF" 0 "0.33" 1 "0.775 V" 0 "0.5" 0 "0.0 fF" 0 "0.0" 0 "2.0" 0 "0.0 Ohm" 0 "0.0 ps" 0 "0" 0 "0.0" 0 "1.0" 0 "1.0" 0 "1000" 0 "1 mA" 0 "26.85" 0 "3.0" 0 "1.11" 0 "0.0" 0 "0.0" 0 "0.0" 0 "0.0" 0 "0.0" 0 "0.0" 0 "26.85" 0 "1.0" 0 "normal" 0 "yes" 0 "Generic" 0 "Generic" 0>
  <GND * 1 440 270 0 0 0 0>
  <.CUSTOMSIM CUSTOM1 1 110 400 0 36 0 0 "\n* one 1 MHz AC run at each reverse bias\nlet vr = vector(51)*0.2\nlet cj = vector(51)\nlet k = 0\nforeach vdc 0 0.2 0.4 0.6 0.8 1 1.2 1.4 1.6 1.8 2 2.2 2.4 2.6 2.8 3 3.2 3.4 3.6 3.8 4 4.2 4.4 4.6 4.8 5 5.2 5.4 5.6 5.8 6 6.2 6.4 6.6 6.8 7 7.2 7.4 7.6 7.8 8 8.2 8.4 8.6 8.8 9 9.2 9.4 9.6 9.8 10\nalter V1 = $vdc\nac lin 1 1meg 1meg\nlet cj[k] = 1e12*imag(i(vpr1))/(2*pi*1e6*0.01)\nlet k = k + 1\ndestroy all\nend\n" 0 "cj;vr" 0 "" 0>
</Components>
<Wires>
  <150 200 150 225 "" 0 0 0>
  <150 225 160 225 "" 0 0 0>
  <160 225 160 250 "" 0 0 0>
  <160 310 160 320 "" 0 0 0>
  <150 140 150 100 "" 0 0 0>
  <150 100 260 100 "" 0 0 0>
  <320 100 400 100 "" 0 0 0>
  <400 100 400 120 "" 0 0 0>
  <400 120 440 120 "" 0 0 0>
  <440 120 440 170 "" 0 0 0>
  <440 230 440 270 "" 0 0 0>
</Wires>
<Diagrams>
  <Rect 600 350 400 270 3 #c0c0c0 1 00 1 0 1 10 1 0 1 4 1 -1 0.2 1 315 0 225 1 0 0 "reverse voltage (V)" "C (pF)" "">
	<"ngspice/cj@vr" #0000ff 2 3 0 0 0>
  </Rect>
</Diagrams>
<Paintings>
</Paintings>
