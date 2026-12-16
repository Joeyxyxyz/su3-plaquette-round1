OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
bit[1] rec;
x $59;
barrier $55, $59, $75;
fin[0] = measure $55;
fin[1] = measure $59;
rec[0] = measure $75;
