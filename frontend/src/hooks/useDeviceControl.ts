import { useQuery } from '@tanstack/react-query'
import { deviceApi } from '../api/devices'

/**
 * Fetches the current property values for a device.
 * Returns data as a Record<string, unknown> where keys are "siid-piid" format.
 */
export function useDeviceStatus(deviceId: string) {
  const query = useQuery({
    queryKey: ['device-status', deviceId],
    queryFn: async () => {
      const result = await deviceApi.getStatus(deviceId)
      if (!result.success || !result.data) {
        return {} as Record<string, unknown>
      }
      // The backend returns data as { "siid-piid": value } or as an object
      // Normalize to Record<string, unknown>
      const data = result.data as Record<string, unknown>
      return data
    },
    enabled: !!deviceId,
    staleTime: 10_000,
    retry: false,
  })

  return {
    data: (query.data ?? {}) as Record<string, unknown>,
    isLoading: query.isLoading,
    refetch: query.refetch,
  }
}
