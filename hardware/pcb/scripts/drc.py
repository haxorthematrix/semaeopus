import pcbnew, sys, re
b=pcbnew.LoadBoard(sys.argv[1])
pcbnew.WriteDRCReport(b, sys.argv[2], pcbnew.EDA_UNITS_MILLIMETRES, True)
r=open(sys.argv[2]).read()
print(re.findall(r"\*\* Found \d+ [^*]+\*\*", r))
