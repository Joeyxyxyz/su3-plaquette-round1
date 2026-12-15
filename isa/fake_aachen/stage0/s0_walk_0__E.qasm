OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
bit[1] rec;
x $105;
barrier $105, $106, $107;
fin[0] = measure $105;
fin[1] = measure $106;
rec[0] = measure $107;
