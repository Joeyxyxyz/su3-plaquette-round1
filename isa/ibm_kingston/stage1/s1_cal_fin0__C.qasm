OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
barrier $68, $67;
fin[0] = measure $68;
fin[1] = measure $67;
