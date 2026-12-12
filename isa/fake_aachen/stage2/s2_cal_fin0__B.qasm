OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
barrier $43, $56;
fin[0] = measure $43;
fin[1] = measure $56;
