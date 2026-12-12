OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
bit[1] rec;
x $23;
barrier $23, $16, $3;
fin[0] = measure $23;
fin[1] = measure $16;
rec[0] = measure $3;
