OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
barrier $19, $35;
fin[0] = measure $19;
fin[1] = measure $35;
