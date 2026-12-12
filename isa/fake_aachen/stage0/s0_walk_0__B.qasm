OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
bit[1] rec;
x $43;
barrier $43, $56, $63;
fin[0] = measure $43;
fin[1] = measure $56;
rec[0] = measure $63;
