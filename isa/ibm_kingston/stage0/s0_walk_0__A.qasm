OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
bit[1] rec;
x $50;
barrier $50, $49, $48;
fin[0] = measure $50;
fin[1] = measure $49;
rec[0] = measure $48;
