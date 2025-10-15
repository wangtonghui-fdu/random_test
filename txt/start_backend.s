.data


mydata:
.byte 0x00

.text
.globl  main
.type   main, @function            

main:
movigl GR1 0x1014||
movigh GR1 0x0107||
movigl GR0 0x0002||
movigh GR0 0x0000||
||store32 GR0 GR1 0x0000

movigl GR1 0x102c||
movigl GR0 0x0000||
movigh GR0 0x0000||
||store32 GR0 GR1 0x0000

movigl GR1 0x0128||
movigh GR1 0x0107||
movigl GR0 0x0000||
movigh GR0 0x0000||
||store32 GR0 GR1 0x0000
movg2c GR0||

