*     Declarations with the layout of the FLUKA 4-5.2 include file of
*     the same name, to compile code that calls FLUKA where FLUKA is not
*     installed. Not part of FLUKA (https://fluka.cern, CERN and INFN).
      PARAMETER ( MXP = MXPSCS )
      COMMON / GENSTK /                CXR    (MXPSCS), CYR    (MXPSCS),
     &                CZR    (MXPSCS), CXRPOL (MXPSCS), CYRPOL (MXPSCS),
     &                CZRPOL (MXPSCS), TKI    (MXPSCS), PLR    (MXPSCS),
     &                WEI    (MXPSCS), AGESEC (MXPSCS), TV    , TVCMS  ,
     &                TVRECL,  TVHEAV, TVBIND,
     &                KPART  (MXPSCS), INFEXT (MXPSCS), NP0   , NP
      SAVE / GENSTK /
