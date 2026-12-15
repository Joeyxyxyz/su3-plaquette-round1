OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
bit[1] rec;
x $95;
barrier $95, $94, $93;
fin[0] = measure $95;
fin[1] = measure $94;
rec[0] = measure $93;
