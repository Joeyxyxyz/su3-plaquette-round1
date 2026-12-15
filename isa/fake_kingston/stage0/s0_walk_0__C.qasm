OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
bit[1] rec;
x $152;
barrier $152, $151, $138;
fin[0] = measure $152;
fin[1] = measure $151;
rec[0] = measure $138;
