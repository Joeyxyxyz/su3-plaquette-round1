OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
bit[1] rec;
x $107;
barrier $97, $107, $108;
fin[0] = measure $97;
fin[1] = measure $107;
rec[0] = measure $108;
