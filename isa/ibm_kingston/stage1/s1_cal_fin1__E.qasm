OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
x $128;
x $129;
barrier $128, $129;
fin[0] = measure $128;
fin[1] = measure $129;
