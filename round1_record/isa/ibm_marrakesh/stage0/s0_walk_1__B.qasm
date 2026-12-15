OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
bit[1] rec;
x $6;
barrier $5, $6, $7;
fin[0] = measure $5;
fin[1] = measure $6;
rec[0] = measure $7;
