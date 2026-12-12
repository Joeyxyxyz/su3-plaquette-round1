OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
bit[1] rec;
x $88;
barrier $90, $89, $88;
fin[0] = measure $90;
fin[1] = measure $89;
rec[0] = measure $88;
