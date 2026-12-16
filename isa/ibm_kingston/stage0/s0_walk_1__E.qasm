OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
bit[1] rec;
x $129;
barrier $128, $129, $118;
fin[0] = measure $128;
fin[1] = measure $129;
rec[0] = measure $118;
