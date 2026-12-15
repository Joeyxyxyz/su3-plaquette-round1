OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
bit[1] rec;
x $31;
barrier $31, $32, $33;
fin[0] = measure $31;
fin[1] = measure $32;
rec[0] = measure $33;
