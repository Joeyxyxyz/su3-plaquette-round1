OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
bit[1] rec;
x $26;
barrier $28, $27, $26;
fin[0] = measure $28;
fin[1] = measure $27;
rec[0] = measure $26;
