OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
x $108;
x $109;
barrier $108, $109;
fin[0] = measure $108;
fin[1] = measure $109;
