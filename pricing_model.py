USERS, USED_GIB, RESERVED_GIB, HOURS = 500, 4, 8, 730
floo = USERS * USED_GIB * 0.0334
vercel_snapshot = USERS * USED_GIB * 0.08
vercel_drive = USERS * USED_GIB * 0.05
daytona_reserved = (USERS * RESERVED_GIB - 5) * 0.000108 * HOURS
daytona_used = (USERS * USED_GIB - 5) * 0.000108 * HOURS
print(f"floo=${floo:.2f} vercel_snapshot=${vercel_snapshot:.2f} vercel_drive=${vercel_drive:.2f} daytona_reserved=${daytona_reserved:.2f} daytona_used=${daytona_used:.2f}")
