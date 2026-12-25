*     Declarations with the layout of the FLUKA 4-5.2 include file of
*     the same name, to compile code that calls FLUKA where FLUKA is not
*     installed. Not part of FLUKA (https://fluka.cern, CERN and INFN).
      PARAMETER ( KPETA0 =  31 )
      PARAMETER ( KPRHOP =  32 )
      PARAMETER ( KPRHO0 =  33 )
      PARAMETER ( KPRHOM =  34 )
      PARAMETER ( KPOME0 =  35 )
      PARAMETER ( KPPHI0 =  96 )
      PARAMETER ( KPDEPP =  53 )
      PARAMETER ( KPDELP =  54 )
      PARAMETER ( KPDEL0 =  55 )
      PARAMETER ( KPDELM =  56 )
      PARAMETER ( KPN14P = 208 )
      PARAMETER ( KPN140 = 209 )
      PARAMETER ( KPK89P =  36 )
      PARAMETER ( KPK890 =  37 )
      PARAMETER ( KPK89M =  38 )
      PARAMETER ( KPAK89 =  39 )
      PARAMETER ( KPS13P = 104 )
      PARAMETER ( KPS130 = 105 )
      PARAMETER ( KPS13M = 106 )
      PARAMETER ( KPXSI0 =  97 )
      PARAMETER ( KPXSIM =  98 )
      PARAMETER ( KDETA0 =   0 )
      PARAMETER ( KDRHOP =   0 )
      PARAMETER ( KDRHO0 = 210 )
      PARAMETER ( KDRHOM =   0 )
      PARAMETER ( KDOME0 = 210 )
      PARAMETER ( KDPHI0 = 210 )
      PARAMETER ( KDDEPP =   0 )
      PARAMETER ( KDDELP =   0 )
      PARAMETER ( KDDEL0 =   0 )
      PARAMETER ( KDDELM =   0 )
      PARAMETER ( KDN14P =   0 )
      PARAMETER ( KDN140 =   0 )
      CHARACTER*8  ANAME
      COMMON / PART /  AM     (-6:IDMAXP), GA     (-6:IDMAXP),
     &                 TAU    (-6:IDMAXP), AMDISC (-6:IDMAXP),
     &                 ZMNABS (-6:IDMAXP), ATNMNA (-6:IDMAXP),
     &                 ATXN14,     ATMN14, RNRN14    (-10:10),
     &                 ICH    (-6:IDMAXP), IBAR   (-6:IDMAXP),
     &                 ISOSYM (-6:IDMAXP), ICHCON (-6:IDMAXP),
     &                 K1     (-6:IDMAXP), K2     (-6:IDMAXP),
     &                 KPTOIP (-6:IDMAXP), IPTOKP (-6:NALLWP),
     &                 KPTOIA (-6:IDMAXP), IATOKP (-6:MXPABL),
     &                 IDCFLG (-6:NALLWP), IPTYPE (-6:NALLWP)
      COMMON / CHPART / ANAME (-6:IDMAXP)
      SAVE / PART /
      SAVE / CHPART /
