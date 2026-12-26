"""Host arithmetic check of tight.py's MSEND instruction sequence."""
assert __debug__
for count in range(1,65471):
 for tail in range(1,129):
  doubled=tail+tail
  low=(count&255)+255+(doubled>>8)
  high=(count>>8)+255+(low>>8)
  actual=(((high&255)<<16)|((low&255)<<8)|(doubled&255))>>1
  assert actual==(count-1)*128+tail
print(65470*128,'logical lengths verified')
