OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
bit[1] rec;
x $14;
barrier $14, $13, $12;
fin[0] = measure $14;
fin[1] = measure $13;
rec[0] = measure $12;
