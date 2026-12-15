OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
barrier $108, $109;
fin[0] = measure $108;
fin[1] = measure $109;
