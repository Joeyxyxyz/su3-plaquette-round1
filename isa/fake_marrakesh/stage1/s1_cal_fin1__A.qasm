OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
x $13;
x $14;
barrier $14, $13;
fin[0] = measure $14;
fin[1] = measure $13;
