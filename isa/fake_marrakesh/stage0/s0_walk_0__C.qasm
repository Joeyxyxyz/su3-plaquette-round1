OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
bit[1] rec;
x $19;
barrier $19, $35, $34;
fin[0] = measure $19;
fin[1] = measure $35;
rec[0] = measure $34;
