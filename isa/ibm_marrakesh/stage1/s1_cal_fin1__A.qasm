OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
x $97;
x $107;
barrier $97, $107;
fin[0] = measure $97;
fin[1] = measure $107;
