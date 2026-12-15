OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
bit[1] rec;
x $110;
barrier $108, $109, $110;
fin[0] = measure $108;
fin[1] = measure $109;
rec[0] = measure $110;
