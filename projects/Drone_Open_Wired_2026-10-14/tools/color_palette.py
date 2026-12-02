"""Presentation sRGB values; schematic wire identities take precedence."""
COLORS={
 'frame':(.10,.115,.13),'printed':(.12,.135,.15),'pcb':(.08,.34,.17),
 'motor_base':(.16,.17,.18),'motor_bell':(.12,.13,.145),'metal':(.68,.70,.72),
 'prop':(.09,.10,.11),'prop_front':(.75,.035,.025),'battery':(.075,.08,.09),
 'receiver':(.055,.06,.065),'foam':(.04,.04,.04),'spacer':(.82,.83,.79),
 'chip':(.055,.055,.06),'inductor':(.16,.16,.17),'camera':(.10,.28,.16),
 'ceramic':(.83,.78,.62),'connector_yellow':(.95,.67,.035),'capacitor':(.10,.11,.13),
 'heatshrink':(.045,.045,.05),'strap':(.06,.06,.065),'antenna':(.05,.05,.055),
 'wire_red':(.77,.025,.018),'wire_black':(.035,.035,.04),'wire_white':(.87,.87,.84),
 'wire_yellow':(.97,.74,.025),'wire_orange':(.95,.30,.015),'wire_green':(.08,.52,.18),
 'wire_blue':(.025,.27,.76),'connector_white':(.87,.86,.81),'gold':(.80,.59,.12),
 'copper':(.67,.30,.10),'lens':(.035,.055,.075)}
def color_for(r):
 key=r['material']
 if r['id'].startswith('Propeller_front'):key='prop_front'
 return COLORS.get(key,COLORS['metal'])
