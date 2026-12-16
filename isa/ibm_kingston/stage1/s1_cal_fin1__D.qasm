OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
x $55;
x $59;
barrier $55, $59;
fin[0] = measure $55;
fin[1] = measure $59;
