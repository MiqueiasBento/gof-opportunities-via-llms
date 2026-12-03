public class C17 {
    interface Conteudo {
        String ler();
    }

    static final class Texto implements Conteudo {
        private final String base;
        Texto(String base) {
            if (base == null) throw new IllegalArgumentException("Texto ausente");
            this.base = base;
        }
        public String ler() { return base; }
    }

    static final class Servico {
        String preparar(Conteudo conteudo, boolean destaque, boolean assinatura) {
            if (conteudo == null) {
                throw new IllegalArgumentException("Conteúdo ausente");
            }
            String saida = conteudo.ler();
            if (destaque && assinatura) {
                saida = "<" + saida + ">";
                saida = saida + "!";
            } else if (destaque) {
                saida = "<" + saida + ">";
            } else if (assinatura) {
                saida = saida + "!";
            }
            return saida;
        }

        boolean vazio(Conteudo conteudo, boolean primeira, boolean segunda) {
            return preparar(conteudo, primeira, segunda).isEmpty();
        }

        int tamanho(Conteudo conteudo, boolean destaque, boolean assinatura) {
            return preparar(conteudo, destaque, assinatura).length();
        }
    }

    public static void main(String[] args) {
        Conteudo conteudo = new Texto("aviso");
        Servico servico = new Servico();
        System.out.println(servico.preparar(conteudo, false, false));
        System.out.println(servico.preparar(conteudo, true, false));
        System.out.println(servico.preparar(conteudo, false, true));
        System.out.println(servico.preparar(conteudo, true, true));
        System.out.println(servico.tamanho(conteudo, true, true));
        System.out.println(servico.vazio(conteudo, false, false));
    }
}
