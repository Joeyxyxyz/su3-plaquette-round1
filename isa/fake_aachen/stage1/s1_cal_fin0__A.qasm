OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
barrier $23, $16;
fin[0] = measure $23;
fin[1] = measure $16;
