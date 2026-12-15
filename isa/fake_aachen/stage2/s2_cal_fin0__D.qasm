OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
barrier $31, $32;
fin[0] = measure $31;
fin[1] = measure $32;
